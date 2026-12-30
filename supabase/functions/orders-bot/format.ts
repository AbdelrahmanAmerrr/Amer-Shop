// تنسيق رسائل الطلب — منفصل عن الدالة عشان يتجرب لوحده
export const SHIP_NOTE = "من يومين لسبع أيام حسب المحافظة";
export const STORE = "عامر برستيج";

const nf = new Intl.NumberFormat("ar-EG");
export const num = (n: unknown) => nf.format(Number(n) || 0);
export const money = (n: unknown) => `${num(n)} ج.م`;

export const STATUS_LABEL: Record<string, string> = {
  new: "جديد",
  confirmed: "مؤكد",
  shipped: "تم الشحن",
  delivered: "تم التسليم",
  cancelled: "ملغي",
};

export const ACTION_STATUS: Record<string, string> = {
  ship: "shipped",
  deliver: "delivered",
  cancel: "cancelled",
  confirm: "confirmed",
};

// كود الطلب: العمود، وإلا من الملاحظات القديمة اللي بيتحفظ فيها [كود: XXXX]
export function orderCode(o: any) {
  const direct = String(o?.order_code || "").trim();
  if (direct) return direct;
  const m = /\[كود: ([A-Za-z0-9]+)\]/.exec(String(o?.notes || ""));
  return m ? m[1] : "";
}

// ملاحظات العميل بس — من غير العلامات اللي بيكتبها الموقع لوحده
export function cleanNotes(o: any) {
  return String(o?.notes || "")
    .split("|")
    .map((x) => x.trim())
    .filter(Boolean)
    .filter((x) => !/^\[(كود|تغليف هدية|الدفع)/.test(x))
    .join(" | ");
}

// طريقة الدفع: العمود لو موجود، وإلا من علامة [الدفع: ...] في الملاحظات
export function payLabel(o: any) {
  if (o?.payment_method) return o.payment_method === "vodafone_cash" ? "فودافون كاش" : "عند الاستلام";
  const m = /\[الدفع: ([^\]]+)\]/.exec(String(o?.notes || ""));
  return m && /فودافون/.test(m[1]) ? "فودافون كاش" : "عند الاستلام";
}

export function payRefOf(o: any) {
  if (o?.payment_ref) return String(o.payment_ref);
  const m = /مرجع:\s*([^\]|]+)/.exec(String(o?.notes || ""));
  return m ? m[1].trim() : "";
}

export function waPhone(p: string) {
  let d = String(p || "").replace(/[^0-9]/g, "");
  if (d.startsWith("00")) d = d.slice(2);
  if (d.startsWith("0")) d = "20" + d.slice(1);
  else if (d.length === 10 && d.startsWith("1")) d = "20" + d;
  return d;
}

export type Item = { name?: string; color?: string | null; qty?: number; price?: number; line_total?: number | null };

export function itemsOf(o: any): Item[] {
  const raw = Array.isArray(o?.items) ? o.items : [];
  if (raw.length) return raw;
  if (o?.product_name) return [{ name: o.product_name, qty: o.quantity || 1, price: o.total, line_total: o.total }];
  return [];
}

// نفس القالب المختصر: إجمالي كل سطر، وخصم عرض الكمية لو موجود، وبعده الإجمالي
export function orderText(o: any) {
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
  lines.push(`🛍️ طلب جديد #${orderCode(o)}`);
  lines.push("");
  for (const r of rows) lines.push(`• ${r.name}${r.color ? ` (${r.color})` : ""} × ${num(r.qty)} = ${num(r.list)}`);
  if (save > 0) lines.push(`خصم عرض الكمية: ${money(save)}`);
  if (o?.gift_wrap) lines.push(`🎁 تغليف هدية: ${wrap ? money(wrap) : "مجاني"}${o.gift_message ? ` — «${o.gift_message}»` : ""}`);
  lines.push("");
  lines.push(`الإجمالي: ${money(o?.total)}`);
  lines.push("");
  const ref = payRefOf(o);
  lines.push(`الدفع: ${payLabel(o)}${ref ? ` · مرجع: ${ref}` : ""}`);
  lines.push(`الشحن: ${SHIP_NOTE}`);
  lines.push("");
  lines.push(`${o?.customer_name || ""} · ${o?.phone || ""}`);
  if (o?.address) lines.push(String(o.address));
  const note = cleanNotes(o);
  if (note) lines.push(`ملاحظات: ${note}`);
  lines.push("");
  lines.push(`الحالة: ${STATUS_LABEL[o?.status] || "جديد"}`);
  return lines.join("\n");
}

// الرسالة اللي صاحب المحل يبعتها للعميل — قالب لكل حالة
function orderBlockText(o: any) {
  const items = itemsOf(o);
  const rows = items.map((i) => `   - ${i.name || "منتج"}${i.color ? ` (${i.color})` : ""} × ${num(i.qty || 1)}`).join("\n");
  const ref = payRefOf(o);
  return [
    `• رقم الطلب: #${orderCode(o)}`,
    rows ? `• المنتجات:\n${rows}` : "",
    `• الإجمالي: ${money(o?.total)}`,
    `• الدفع: ${payLabel(o)}${ref ? ` (مرجع: ${ref})` : ""}`,
    o?.address ? `• العنوان: ${o.address}` : "",
  ].filter(Boolean).join("\n");
}

export function customerText(o: any, status?: string) {
  const st = status || o?.status || "new";
  const head = `أهلاً ${o?.customer_name || ""} 👋`;
  const voda = payLabel(o) === "فودافون كاش";
  const block = orderBlockText(o);
  if (st === "shipped") {
    return `${head}\nتم شحن طلبك من ${STORE} 🚚\n\n${block}\n\n${voda ? "" : "برجاء تجهيز المبلغ عند الاستلام. "}شكرًا لثقتك 💛`;
  }
  if (st === "delivered") {
    return `${head}\nتم تسليم طلبك من ${STORE} 📦\n\n${block}\n\nنتمنى إن الطلب عجبك 💛 ولو عندك أي ملاحظة ابعتهالنا.`;
  }
  if (st === "cancelled") {
    return `${head}\nتم إلغاء طلبك من ${STORE} بناءً على طلبك.\n\n${block}\n\nيسعدنا خدمتك في أي وقت 💛`;
  }
  const tail = voda
    ? "هنراجع تحويل فودافون كاش ونأكدلك الطلب. لو لسه مابعتتش صورة التحويل ابعتها هنا 💛"
    : "يرجى مراجعة البيانات والرد بالرقم:\n1️⃣ تأكيد الطلب\n2️⃣ طلب مساعدة\n3️⃣ إضافة للطلب";
  return `${head}\nتم استلام طلبك من ${STORE}\n\n${block}\n\n${tail}`;
}

// لينك واتساب العميل بالقالب المناسب لحالته
export function waLink(o: any, status?: string) {
  const wa = waPhone(o?.phone);
  if (!wa) return "";
  return `https://wa.me/${wa}?text=${encodeURIComponent(customerText(o, status || o?.status))}`;
}

export function keyboard(o: any) {
  const id = String(o.id);
  const wa = waPhone(o.phone);
  const rows: any[] = [];
  if (wa) {
    rows.push([{ text: "💬 ابعته للعميل", url: waLink(o, o.status) }]);
  }
  rows.push([
    { text: "🚚 تم الشحن", callback_data: `st:ship:${id}` },
    { text: "📦 تم التسليم", callback_data: `st:deliver:${id}` },
  ]);
  rows.push([{ text: "❌ ألغي", callback_data: `st:cancel:${id}` }]);
  return { inline_keyboard: rows };
}
