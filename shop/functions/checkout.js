// /checkout — Stripe (primary) or PayPal (fallback)
import { json, PRODUCTS } from "./api/_shared.js";

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);

  if (request.method === "OPTIONS") {
    return new Response(null, {
      status: 204,
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
      },
    });
  }

  if (request.method !== "POST") {
    return json({ error: "Method not allowed. Use POST." }, 405);
  }

  let data = {};
  try { data = await request.json(); } catch (_) {}

  const plan = data.plan || "single";
  const product = PRODUCTS[plan];
  if (!product) return json({ error: "Pogrešan plan." }, 400);

  const email = (data.email || "").trim().substring(0, 250);

  // Stripe (primary)
  if (env.STRIPE_SECRET_KEY) {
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
          "metadata[plan]": plan, "metadata[email]": email,
        }),
      });
      const s = await r.json();
      if (!r.ok) {
        // Stripe failed — fall through to PayPal fallback
      } else {
        return json({ ok: true, checkout_url: s.url, provider: "stripe", amount: product.price + " EUR" });
      }
    } catch (e) {
      // Stripe error — fall through to PayPal fallback
    }
  }

  // PayPal (fallback)
  const biz = env.PAYPAL_EMAIL || "emir_p_win@hotmail.com";
  const amt = product.price.toFixed(2);
  const u = "https://www.paypal.com/cgi-bin/webscr"
    + "?cmd=_xclick"
    + "&business=" + encodeURIComponent(biz)
    + "&item_name=" + encodeURIComponent(product.name)
    + "&item_number=" + encodeURIComponent(plan)
    + "&amount=" + amt + "&currency_code=EUR"
    + "&return=" + encodeURIComponent(url.origin + "/hvala.html")
    + "&cancel_return=" + encodeURIComponent(url.origin + "/")
    + "&custom=" + encodeURIComponent(JSON.stringify({ plan, email, amount: amt }))
    + "&notify_url=" + encodeURIComponent(url.origin + "/webhook");
  return json({
    ok: true, checkout_url: u, provider: "paypal", amount: amt + " EUR", item_name: product.name,
    msg: "Preusmeravamo na PayPal — radi u Bosni i Hercegovini bez dodatne konfiguracije.",
  });
}
