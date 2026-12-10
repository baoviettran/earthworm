import { ref } from "vue";

/**
 * Sentence audio is pre-generated with Piper (scripts/vi/gen_audio.py) and served from
 * /audio/{us|gb}/<slug>.mp3. Youdao stopped voicing whole sentences, so the web server only
 * falls back to it (with the audio= query below) for files that do not exist, e.g. single words.
 */
export function audioSlug(english: string): string {
  return english
    .toLowerCase()
    .replace(/['\u2019]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

export enum PronunciationType {
  American = "American",
  British = "British",
}

export const pronunciationLabels: { [key in PronunciationType]: string } = {
  [PronunciationType.American]: "Giọng Mỹ",
  [PronunciationType.British]: "Giọng Anh",
};

const PRONUNCIATION_TYPE = "pronunciationType";
const pronunciation = ref<PronunciationType>(PronunciationType.American); // Mặc định giọng Mỹ
export function usePronunciation() {
  loadCache();

  function loadCache() {
    const type = getStore() || pronunciation.value;
    setStore(type);
  }

  function setStore(value: PronunciationType) {
    pronunciation.value = value;
    localStorage.setItem(PRONUNCIATION_TYPE, value);
  }

  function getStore(): PronunciationType {
    return localStorage.getItem(PRONUNCIATION_TYPE) as PronunciationType;
  }

  function getPronunciationType(): number {
    return pronunciation.value === PronunciationType.American ? 2 : 1;
  }

  function getPronunciationOptions() {
    return Object.entries(pronunciationLabels).map(([key, value]) => {
      return {
        label: value,
        value: key,
      };
    });
  }

  function getPronunciationUrl(english: string | undefined): string {
    const text = english ?? "";
    const accent = getPronunciationType() === 2 ? "us" : "gb";
    return `/audio/${accent}/${audioSlug(text)}.mp3?audio=${encodeURIComponent(text)}`;
  }

  // 切换发音
  function togglePronunciation(type: PronunciationType) {
    if (type !== pronunciation.value) setStore(type);
  }

  return {
    pronunciation,
    getPronunciationOptions,
    getPronunciationUrl,
    togglePronunciation,
  };
}
