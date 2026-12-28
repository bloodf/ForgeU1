import en from "../../content/messages/en-GB.json";
import ptBR from "../../content/messages/pt-BR.json";
import ptPT from "../../content/messages/pt-PT.json";
import es from "../../content/messages/es-ES.json";
import fr from "../../content/messages/fr-FR.json";
import de from "../../content/messages/de-DE.json";
import it from "../../content/messages/it-IT.json";
import pl from "../../content/messages/pl-PL.json";
import tr from "../../content/messages/tr-TR.json";
import ja from "../../content/messages/ja-JP.json";
import ko from "../../content/messages/ko-KR.json";
import zhCN from "../../content/messages/zh-CN.json";
import zhTW from "../../content/messages/zh-TW.json";
import ru from "../../content/messages/ru-RU.json";
import he from "../../content/messages/he-IL.json";
import type { Locale } from "./i18n";

export type Messages = typeof en;
const catalogs: Record<Locale, Partial<Messages>> = {
  "en-GB": en, "pt-BR": ptBR, "pt-PT": ptPT, "es-ES": es, "fr-FR": fr,
  "de-DE": de, "it-IT": it, "pl-PL": pl, "tr-TR": tr, "ja-JP": ja,
  "ko-KR": ko, "zh-CN": zhCN, "zh-TW": zhTW, "ru-RU": ru, "he-IL": he,
};
export function getMessages(locale: Locale): Messages {
  return { ...en, ...catalogs[locale] };
}
