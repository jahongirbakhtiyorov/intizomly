import WebApp from "@twa-dev/sdk";

export const isTelegram = Boolean(WebApp.initData);

export function initTelegram() {
  if (!isTelegram) return;
  WebApp.ready();
  WebApp.expand();
  document.documentElement.dataset.theme = WebApp.colorScheme;
}

export const getInitData = () => WebApp.initData;
