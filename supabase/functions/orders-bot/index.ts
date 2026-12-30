// Supabase Edge Function: orders-bot
// ------------------------------------------------------------------
// ١) الموقع بينده عليه بعد ما يحفظ الطلب: {action:"notify", code}
//    → يبعت رسالة تيليجرام لصاحب المحل فيها الطلب كامل + أزرار.
// ٢) تيليجرام بينده عليه (webhook) لما صاحب المحل يدوس زرار:
//    → يحدّث حالة الطلب في قاعدة البيانات ويعدّل الرسالة.
//
// التوكن مش في كود الواجهة: TELEGRAM_BOT_TOKEN و TELEGRAM_CHAT_ID
// متخزنين في أسرار الدالة (Supabase secrets).

import { ACTION_STATUS, keyboard, orderCode, orderText, STATUS_LABEL, waLink } from "./format.ts";

const TG_TOKEN = Deno.env.get("TELEGRAM_BOT_TOKEN") || "";
const TG_CHAT = Deno.env.get("TELEGRAM_CHAT_ID") || "";
const HOOK_SECRET = Deno.env.get("TG_HOOK_SECRET") || "";
const SUPA_URL = Deno.env.get("SUPABASE_URL") || "";
const SERVICE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || "";

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};

async function db(path: string, init: RequestInit = {}) {
  return fetch(`${SUPA_URL}/rest/v1/${path}`, {
    ...init,
    headers: {
      apikey: SERVICE_KEY,
      Authorization: `Bearer ${SERVICE_KEY}`,
      "Content-Type": "application/json",
      ...(init.headers || {}),
    },
  });
}

async function getOrder(by: { code?: string; id?: string }) {
  const code = String(by.code || "").replace(/[^A-Za-z0-9]/g, "");
  // الطلبات القديمة كودها متخزن في الملاحظات ([كود: XXXX]) مش في العمود
  const q = by.id
    ? `id=eq.${encodeURIComponent(by.id)}`
    : `or=(order_code.eq.${code},notes.ilike.*${code}*)`;
  const r = await db(`orders?${q}&select=*&limit=1`);
  if (!r.ok) return null;
  const rows = await r.json().catch(() => []);
  return Array.isArray(rows) && rows[0] ? rows[0] : null;
}

async function tg(method: string, payload: Record<string, unknown>) {
  const r = await fetch(`https://api.telegram.org/bot${TG_TOKEN}/${method}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const j = await r.json().catch(() => ({}));
  return { ok: r.ok && j.ok !== false, body: j };
}

async function handleNotify(code: string) {
  if (!TG_TOKEN || !TG_CHAT) return { ok: false, error: "not_configured" };
  if (!code) return { ok: false, error: "no_code" };
  const order = await getOrder({ code });
  if (!order) return { ok: false, error: "order_not_found" };
  // نرفض الطلبات القديمة عشان محدش يبعت إشعارات وهمية
  const age = Date.now() - new Date(order.created_at || 0).getTime();
  if (!(age >= 0 && age < 6 * 60 * 60 * 1000)) return { ok: false, error: "order_too_old" };

  const sent = await tg("sendMessage", {
    chat_id: TG_CHAT,
    text: orderText(order),
    reply_markup: keyboard(order),
    disable_web_page_preview: true,
  });
  return { ok: sent.ok, error: sent.ok ? undefined : sent.body };
}

async function handleCallback(cq: any) {
  const data = String(cq?.data || "");
  const [, action, id] = data.split(":");
  const status = ACTION_STATUS[action];
  const cqId = cq?.id;
  if (!status || !id) {
    await tg("answerCallbackQuery", { callback_query_id: cqId, text: "زرار مش معروف" });
    return { ok: false };
  }
  const order = await getOrder({ id });
  if (!order) {
    await tg("answerCallbackQuery", { callback_query_id: cqId, text: "الطلب مش موجود" });
    return { ok: false };
  }
  const r = await db(`orders?id=eq.${encodeURIComponent(id)}`, {
    method: "PATCH",
    headers: { Prefer: "return=representation" },
    body: JSON.stringify({ status }),
  });
  if (!r.ok) {
    await tg("answerCallbackQuery", { callback_query_id: cqId, text: "تعذّر تحديث الطلب" });
    return { ok: false };
  }
  const updated = (await r.json().catch(() => []))[0] || { ...order, status };
  await tg("answerCallbackQuery", { callback_query_id: cqId, text: `تم: ${STATUS_LABEL[status]}` });
  // رسالة جديدة فيها زرار واتساب العميل جاهز على الحالة الجديدة — من غير ما يرجع للرسالة الأصلية
  const link = waLink(updated, status);
  const chatId = cq?.message?.chat?.id || TG_CHAT;
  let waSent = false;
  if (link) {
    const sent = await tg("sendMessage", {
      chat_id: chatId,
      text: `✅ تم: ${STATUS_LABEL[status]} — طلب #${orderCode(updated)}\nابعت للعميل من الزرار:`,
      reply_markup: { inline_keyboard: [[{ text: `💬 واتساب العميل — ${STATUS_LABEL[status]}`, url: link }]] },
      disable_web_page_preview: true,
    });
    waSent = sent.ok;
  }
  if (cq?.message?.message_id) {
    await tg("editMessageText", {
      chat_id: cq.message.chat?.id || TG_CHAT,
      message_id: cq.message.message_id,
      text: orderText(updated),
      reply_markup: keyboard(updated),
      disable_web_page_preview: true,
    });
  }
  return { ok: true, status, wa_sent: waSent };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });

  let body: any = {};
  try {
    body = await req.json();
  } catch (_) {
    body = {};
  }

  // webhook من تيليجرام
  if (body && (body.update_id || body.callback_query || body.message)) {
    if (HOOK_SECRET && req.headers.get("x-telegram-bot-api-secret-token") !== HOOK_SECRET) {
      return new Response("forbidden", { status: 403 });
    }
    if (body.callback_query) {
      const out = await handleCallback(body.callback_query);
      return new Response(JSON.stringify(out), { headers: { ...CORS, "Content-Type": "application/json" } });
    }
    if (body.message) {
      // أي رسالة للبوت: نرد بالـchat id عشان يتسجل في الإعدادات
      const chatId = body.message.chat?.id;
      if (chatId) await tg("sendMessage", { chat_id: chatId, text: `تم الربط ✅\nchat id: ${chatId}` });
      return new Response(JSON.stringify({ ok: true, chat_id: chatId }), { headers: { ...CORS, "Content-Type": "application/json" } });
    }
    return new Response(JSON.stringify({ ok: true }), { headers: { ...CORS, "Content-Type": "application/json" } });
  }

  // نداء من الموقع بعد تسجيل الطلب
  if (body?.action === "notify") {
    const out = await handleNotify(String(body.code || "").replace(/[^A-Za-z0-9]/g, ""));
    return new Response(JSON.stringify(out), { headers: { ...CORS, "Content-Type": "application/json" } });
  }

  return new Response(JSON.stringify({ ok: false, error: "unknown_action" }), {
    status: 400,
    headers: { ...CORS, "Content-Type": "application/json" },
  });
});
