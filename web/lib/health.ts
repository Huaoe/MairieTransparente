export async function health(check: () => Promise<void>) {
  const headers = { "Cache-Control": "no-store" };
  try {
    await check();
    return Response.json({ status: "ok" }, { headers });
  } catch {
    return Response.json(
      { error: { code: "SERVICE_UNAVAILABLE", message: "Service indisponible." } },
      { status: 503, headers },
    );
  }
}
