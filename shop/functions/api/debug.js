import { json } from "./_shared.js";

export function onRequest(context) {
  const env = context.env;
  return json({
    nv_key_length: env.NVIDIA_API_KEY ? env.NVIDIA_API_KEY.length : "UNDEFINED",
    nv_key_prefix: env.NVIDIA_API_KEY ? env.NVIDIA_API_KEY.substring(0, 15) : "undefined",
    has_xai: !!env.XAI_API_KEY,
    has_mistral: !!env.MISTRAL_API_KEY,
    has_deepseek: !!env.DEEPSEEK_API_KEY,
    paypal_email: env.PAYPAL_EMAIL || "unset",
  });
}
