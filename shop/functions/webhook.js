// /webhook — PayPal IPN webhook
export async function onRequest(context) {
  const { request } = context;

  if (request.method === "OPTIONS") {
    return new Response(null, {
      status: 204,
      headers: { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "POST,OPTIONS", "Access-Control-Allow-Headers": "Content-Type" },
    });
  }

  if (request.method !== "POST") {
    return new Response("Method Not Allowed", { status: 405 });
  }

  const ct = request.headers.get("content-type") || "";
  const body = ct.includes("application/json") ? JSON.stringify(await request.json()) : await request.text();
  console.log("PAYPAL_IPN:" + body);
  return new Response("OK", { status: 200 });
}
