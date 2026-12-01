const API = "https://api.telegram.org/bot";

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/webhook") {
      return new Response("Not found", { status: 404 });
    }
    if (request.method !== "POST") {
      return new Response("Method not allowed", { status: 405 });
    }

    const secretHeader = request.headers.get("X-Telegram-Bot-Api-Secret-Token");
    if (!env.TELEGRAM_SECRET || secretHeader !== env.TELEGRAM_SECRET) {
      return new Response("No autorizado", { status: 401 });
    }

    let update;
    try {
      update = await request.json();
    } catch {
      return new Response("Bad request", { status: 400 });
    }

    await manejarUpdate(update, env);
    return new Response("OK", { status: 200 });
  },
};

async function llamarTelegram(env, metodo, payload) {
  const respuesta = await fetch(`${API}${env.BOT_TOKEN}/${metodo}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!respuesta.ok) {
    console.error("Error de Telegram en", metodo, await respuesta.text());
  }
  return respuesta;
}

async function manejarUpdate(update, env) {
  if (update.callback_query) {
    const callback = update.callback_query;
    if (callback.data === "tome_agua") {
      await llamarTelegram(env, "answerCallbackQuery", {
        callback_query_id: callback.id,
        text: "¡Bien ahí! 💧 Seguí así.",
      });
    }
    return;
  }

  if (update.message && update.message.text) {
    const texto = update.message.text.trim().toLowerCase();
    if (
      texto.startsWith("/start") ||
      texto.startsWith("/ayuda") ||
      texto.startsWith("/help")
    ) {
      await llamarTelegram(env, "sendMessage", {
        chat_id: update.message.chat.id,
        text: "💧 Soy tu recordatorio de agua. Te escribo cada hora y podés tocar «Ya tomé agua» cuando cumplas.",
      });
    }
  }
}
