// Tylko do testów lokalnych (DEBUG=1 w pliku .dev.vars, którego nie ma w repozytorium ani we wdrożeniu):
// zwraca embeddingi bge-m3 z Workers AI, żeby porównać je z embeddingami z Ollamy.
export async function onRequestPost({ request, env }) {
  if (env.DEBUG !== "1") return new Response("Not found", { status: 404 });
  const { teksty } = await request.json();
  const wynik = await env.AI.run(env.MODEL_EMB || "@cf/baai/bge-m3", { text: teksty.slice(0, 20) });
  return Response.json({ data: wynik.data });
}

// Surowa odpowiedź modelu generującego (z polem usage) — do oszacowania kosztu w neuronach.
export async function onRequestPut({ request, env }) {
  if (env.DEBUG !== "1") return new Response("Not found", { status: 404 });
  const { model, messages, extra } = await request.json();
  const t = Date.now();
  const wynik = await env.AI.run(model || env.MODEL_GEN, { messages, temperature: 0, seed: 42, max_tokens: 400, ...(extra || {}) });
  return Response.json({ ms: Date.now() - t, wynik });
}
