// Supabase Edge Function: orders-bot
// ------------------------------------------------------------------
// ١) الموقع بينده عليه بعد ما يحفظ الطلب: {action:"notify", code}
//    → يبعت رسالة تيليجرام لصاحب المحل فيها الطلب كامل + أزرار.
// ٢) تيليجرام بينده عليه (webhook) لما صاحب المحل يدوس زرار:
//    → يحدّث حالة الطلب في قاعدة البيانات ويعدّل الرسالة.
//
// التوكن مش في كود الواجهة: TELEGRAM_BOT_TOKEN و TELEGRAM_CHAT_ID
// متخزنين في أسرار الدالة (Supabase secrets).

const TG_TOKEN = Deno.env.get("TELEGRAM_BOT_TOKEN") || "";
const TG_CHAT = Deno.env.get("TELEGRAM_CHAT_ID") || "";
const HOOK_SECRET = Deno.env.get("TG_HOOK_SECRET") || "";
const SUPA_URL = Deno.env.get("SUPABASE_URL") || "";
const SERVICE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") || "";

const SHIP_NOTE = "من يومين لسبع أيام حسب المحافظة";
const STORE = "عامر برستيج";

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};

const nf = new Intl.NumberFormat("ar-EG");
const num = (n: unknown) => nf.format(Number(n) || 0);
const money = (n: unknown) => `${num(n)} ج.م`;

const STATUS_LABEL: Record<string, string> = {
  new: "جديد",
  confirmed: "مؤكد",
  shipped: "تم الشحن",
  delivered: "تم التسليم",
  cancelled: "ملغي",
};
const ACTION_STATUS: Record<string, string> = {
  ship: "shipped",
  deliver: "delivered",
  cancel: "cancelled",
  confirm: "confirmed",
};

function waPhone(p: string) {
  let d = String(p || "").replace(/[^0-9]/g, "");
  if (d.startsWith("00")) d = d.slice(2);
  if (d.startsWith("0")) d = "20" + d.slice(1);
  else if (d.length === 10 && d.startsWith("1")) d = "20" + d;
  return d;
}

type Item = { name?: string; color?: string | null; qty?: number; price?: number; line_total?: number | null };

function itemsOf(o: any): Item[] {
  const raw = Array.isArray(o?.items) ? o.items : [];
  if (raw.length) return raw;
  if (o?.product_name) return [{ name: o.product_name, qty: o.quantity || 1, price: o.total, line_total: o.total }];
  return [];
}

// نفس القالب المختصر اللي بيتقرأ في نظرة: إجمالي كل سطر، وخصم عرض الكمية لو موجود، وبعده الإجمالي
function orderText(o: any) {
  const items = itemsOf(o);
  const rows = items.map((i) => {
    const qty = Number(i.qty) || 1;
    const unit = Number(i.price) || 0;
    return { name: i.name || "منتج", color: i.color || "", qty, list: unit * qty, alloc: i.line_total == null ? unit * qty : Number(i.line_total) };
  });
  const listTotal = rows.reduce((s, r) => s + r.list, 0);
  const realTotal = rows.reduce((s, r) => s + r.alloc, 0);
  const save = Math.max(0, listTotal - realTotal);
  const wrap = Number(o?.gift_wrap_cost) || 0;

  const lines: string[] = [];
  lines.push(`🛍️ طلب جديد #${o.order_code || ""}`);
  lines.push("");
  for (const r of rows) lines.push(`• ${r.name}${r.color ? ` (${r.color})` : ""} × ${num(r.qty)} = ${num(r.list)}`);
  if (save > 0) lines.push(`خصم عرض الكمية: ${money(save)}`);
  if (o?.gift_wrap) lines.push(`🎁 تغليف هدية: ${wrap ? money(wrap) : "مجاني"}${o.gift_message ? ` — «${o.gift_message}»` : ""}`);
  lines.push("");
  lines.push(`الإجمالي: ${money(o?.total)}`);
  lines.push("");
  const pay = o?.payment_method === "vodafone_cash" ? "فودافون كاش" : "عند الاستلام";
  lines.push(`الدفع: ${pay}${o?.payment_ref ? ` · مرجع: ${o.payment_ref}` : ""}`);
  lines.push(`الشحن: ${SHIP_NOTE}`);
  lines.push("");
  lines.push(`${o?.customer_name || ""} · ${o?.phone || ""}`);
  if (o?.address) lines.push(String(o.address));
  if (o?.notes) lines.push(`ملاحظات: ${o.notes}`);
  lines.push("");
  lines.push(`الحالة: ${STATUS_LABEL[o?.status] || "جديد"}`);
  return lines.join("\n");
}

// الرسالة اللي صاحب المحل يبعتها للعميل (نفس قالب لوحة التحكم)
function customerText(o: any) {
  const items = itemsOf(o);
  const rows = items.map((i) => `   - ${i.name || "منتج"}${i.color ? ` (${i.color})` : ""} × ${i.qty || 1}`).join("\n");
  const pay = o?.payment_method === "vodafone_cash" ? "فودافون كاش" : "عند الاستلام";
  return [
    `أهلاً ${o?.customer_name || ""} 👋`,
    `تم استلام طلبك من ${STORE}`,
    "",
    `• رقم الطلب: #${o?.order_code || ""}`,
    rows ? `• المنتجات:\n${rows}` : "",
    `• الإجمالي: ${money(o?.total)}`,
    `• الدفع: ${pay}`,
    o?.address ? `• العنوان: ${o.address}` : "",
    "",
    "يرجى مراجعة البيانات والرد بالرقم:",
    "1️⃣ تأكيد الطلب",
    "2️⃣ طلب مساعدة",
    "3️⃣ إضافة للطلب",
  ].filter((x) => x !== "").join("\n");
}

function keyboard(o: any) {
  const id = String(o.id);
  const wa = waPhone(o.phone);
  const rows: any[] = [];
  if (wa) {
    rows.push([{ text: "💬 ابعته للعميل", url: `https://wa.me/${wa}?text=${encodeURIComponent(customerText(o))}` }]);
  }
  rows.push([
    { text: "🚚 تم الشحن", callback_data: `st:ship:${id}` },
    { text: "📦 تم التسليم", callback_data: `st:deliver:${id}` },
  ]);
  rows.push([{ text: "❌ ألغي", callback_data: `st:cancel:${id}` }]);
  return { inline_keyboard: rows };
}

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
  const q = by.id ? `id=eq.${encodeURIComponent(by.id)}` : `order_code=eq.${encodeURIComponent(by.code || "")}`;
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
  if (cq?.message?.message_id) {
    await tg("editMessageText", {
      chat_id: cq.message.chat?.id || TG_CHAT,
      message_id: cq.message.message_id,
      text: orderText(updated),
      reply_markup: keyboard(updated),
      disable_web_page_preview: true,
    });
  }
  return { ok: true, status };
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
