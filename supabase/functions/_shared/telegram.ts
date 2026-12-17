export type TelegramUser = { id: number; first_name?: string; username?: string; language_code?: string };

const hex = (bytes: ArrayBuffer) => [...new Uint8Array(bytes)].map((b) => b.toString(16).padStart(2, "0")).join("");

export async function verifyInitData(initData: string, botToken: string, maxAgeSeconds = 86400): Promise<TelegramUser> {
  if (!initData || !botToken) throw new Error("Missing Telegram initData or bot token");
  const params = new URLSearchParams(initData);
  const receivedHash = params.get("hash");
  if (!receivedHash) throw new Error("Missing Telegram hash");
  params.delete("hash");
  const authDate = Number(params.get("auth_date") || 0);
  const now = Math.floor(Date.now() / 1000);
  if (!authDate || authDate > now + 60 || now - authDate > maxAgeSeconds) throw new Error("Telegram initData expired");
  const dataCheckString = [...params.entries()].sort(([a], [b]) => a.localeCompare(b)).map(([k, v]) => `${k}=${v}`).join("\n");
  const encoder = new TextEncoder();
  const key1 = await crypto.subtle.importKey("raw", encoder.encode("WebAppData"), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const secret = await crypto.subtle.sign("HMAC", key1, encoder.encode(botToken));
  const key2 = await crypto.subtle.importKey("raw", secret, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const calculated = hex(await crypto.subtle.sign("HMAC", key2, encoder.encode(dataCheckString)));
  if (calculated.length !== receivedHash.length || !crypto.subtle) throw new Error("Invalid Telegram signature");
  let diff = 0; for (let i = 0; i < calculated.length; i++) diff |= calculated.charCodeAt(i) ^ receivedHash.charCodeAt(i);
  if (diff !== 0) throw new Error("Invalid Telegram signature");
  const userRaw = params.get("user");
  if (!userRaw) throw new Error("Missing Telegram user");
  const user = JSON.parse(userRaw) as TelegramUser;
  if (!Number.isSafeInteger(user.id) || user.id <= 0) throw new Error("Invalid Telegram user");
  return user;
}

export function isOwner(id: number): boolean {
  const ownerId = Deno.env.get("OWNER_TELEGRAM_ID") || "";
  return /^\d+$/.test(ownerId) && String(id) === ownerId;
}
