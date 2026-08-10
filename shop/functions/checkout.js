// functions/checkout.js — Stripe (primary) or PayPal (fallback)
// Inline constants — no external import (avoids CF build errors from missing _shared.js)
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type",
};
function json(d, status = 200) {
  return new Response(JSON.stringify(d), {
    status,
    headers: { "Content-Type": "application/json", ...CORS },
  });
}
const PRODUCTS = {
  single:  { name: "Jedan beat — sevdalinka/turbo", price: 7.50,  desc: "MP3 320 kbps, netagovan, za demo i objave" },
  pack:    { name: "Pack 5 Balkan beatova",       price: 27.50, desc: "5 beatova, MP3 + WAV, stemovi, komercijalna licenca" },
  custom:  { name: "Beat po narudzbi",             price: 45.00, desc: "Pravljen za tvoj tekst, WAV + stemovi" },
};

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);

  if (request.method === "OPTIONS") {
    return new Response(null, {
      status: 204,
      headers: { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "POST,OPTIONS", "Access-Control-Allow-Headers": "Content-Type" },
    });
  }
  if (request.method !== "POST") {
    return json({ error: "Method not allowed. Use POST /api/checkout." }, 405);
  }

  let data = {};
  try { data = await request.json(); } catch (_) {}

  const plan = data.plan || "single";
  const product = PRODUCTS[plan];
  if (!product) return json({ error: "Pogrešan plan." }, 400);
  const email = (data.email || "").trim().substring(0, 250);

  // Stripe (primary) — only if a valid key is present
  if (env.STRIPE_SECRET_KEY && env.STRIPE_SECRET_KEY.startsWith("sk_")) {
    try {
      const r = await fetch("https://api.stripe.com/v1/checkout/sessions", {
        method: "POST",
        headers: {
          "Authorization": "Bearer " + env.STRIPE_SECRET_KEY,
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: new URLSearchParams({
          "payment_method_types[]": "card", mode: "payment",
          "line_items[0][price_data][currency]": "eur",
          "line_items[0][price_data][product_data][name]": product.name,
          "line_items[0][price_data][product_data][description]": product.desc,
          "line_items[0][price_data][unit_amount]": Math.round(product.price * 100),
          "line_items[0][quantity]": "1",
          success_url: env.STRIPE_SUCCESS_URL || url.origin + "/hvala.html",
          cancel_url: env.STRIPE_CANCEL_URL || url.origin + "/",
          "metadata[plan]": plan, "metadata[email]": email || "",
        }),
      });
      const s = await r.json();
      if (r.ok) return json({ ok: true, checkout_url: s.url, provider: "stripe", amount: product.price + " EUR" });
      // Stripe failed → fall through to PayPal
    } catch (e) { /* Stripe error — fall through to PayPal */ }
  }

  // PayPal (fallback) — always works
  // Note: CF Pages returns env vars as "KEY=value" format in some contexts — extract after '='
  const rawBiz = env.PAYPAL_EMAIL || "";
  const biz = rawBiz.includes("@") ? rawBiz : (rawBiz.split("=")[1] || "shop@wedocaremusic.com");
  const amt = product.price.toFixed(2);
  let rawOrigin = env.RETURN_ORIGIN || env.PAYPAL_RETURN_ORIGIN || "";
  // CF Pages binding returns "KEY=value" in some contexts — extract after '='
  let origin = rawOrigin;
  if (origin.includes("=") && !origin.startsWith("http")) origin = origin.split("=")[1] || "https://wdc-shop.pages.dev";
  if (!origin.startsWith("http")) origin = "https://wdc-shop.pages.dev";
  const u = "https://www.paypal.com/cgi-bin/webscr"
    + "?cmd=_xclick&business=" + encodeURIComponent(biz)
    + "&item_name=" + encodeURIComponent(product.name)
    + "&item_number=" + encodeURIComponent(plan)
    + "&amount=" + amt + "&currency_code=EUR"
    + "&return=" + encodeURIComponent(origin + "/hvala.html")
    + "&cancel_return=" + encodeURIComponent(origin + "/")
    + "&custom=" + encodeURIComponent(JSON.stringify({ plan, email, amount: amt }))
    + "&notify_url=" + encodeURIComponent(origin + "/webhook");

  return json({
    ok: true,
    checkout_url: u,
    provider: "paypal",
    amount: amt + " EUR",
    item_name: product.name,
    msg: "Preusmeravamo na PayPal — radi u Bosni i Hercegii bez dodatne konfiguracije.",
  });
}
