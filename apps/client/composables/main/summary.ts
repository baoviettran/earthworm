import { onMounted, ref } from "vue";

import { fetchDailySentence } from "~/api/tool";

const showModal = ref(false);
export function useSummary() {
  function showSummary() {
    showModal.value = true;
  }

  function hideSummary() {
    showModal.value = false;
  }

  return {
    showModal,
    showSummary,
    hideSummary,
  };
}

export const defaultEnSentence = "To be, or not to be, that is the question.";
export const defaultZhSentence = "Tồn tại hay không tồn tại, đó là câu hỏi.";

const enSentence = ref(defaultEnSentence);
const zhSentence = ref(defaultZhSentence);
const hasLoadingDailySentence = ref(false);

export const resetSentenceLoading = () => (hasLoadingDailySentence.value = false);

export function useDailySentence() {
  const getDailySentence = async () => {
    if (!hasLoadingDailySentence.value) {
      hasLoadingDailySentence.value = true;
      const { en } = await fetchDailySentence().catch((err) => {
        hasLoadingDailySentence.value = false;
        return Promise.reject(err);
      });
      enSentence.value = en;
      // iciba only provides a Chinese translation, which Vietnamese learners cannot use.
      zhSentence.value = "";
    }
  };

  onMounted(() => {
    getDailySentence();
  });

  return {
    enSentence,
    zhSentence,
    getDailySentence,
  };
}
