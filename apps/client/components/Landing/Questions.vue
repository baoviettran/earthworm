<template>
  <section
    class="body-font overflow-hidden pt-24 text-gray-600"
    id="faq"
  >
    <CommonTitle
      title="Câu hỏi thường gặp"
      :description="[`Nếu bạn không tìm thấy nội dung mình cần, hãy tham gia nhóm Telegram`, `Chúng mình sẽ phản hồi bạn sớm nhất có thể!`]"
    />
    <div class="divide-y divide-gray-100 py-16 dark:divide-gray-800">
      <template
        v-for="(qsItem, qsIndex) in QUESTIONS"
        :key="qsIndex"
      >
        <details
          class="group"
          :open="qsIndex === 0"
        >
          <summary class="flex cursor-pointer items-center justify-between py-5">
            <h2 class="text-base font-medium text-black dark:text-gray-300 lg:text-lg">
              {{ qsItem.title }}
            </h2>
            <UIcon
              name="i-ph-caret-right-bold"
              class="icon h-6 w-6"
            ></UIcon>
          </summary>
          <div
            class="transition-max-height mb-4 overflow-hidden duration-500 ease-in-out dark:text-gray-500"
          >
            <template
              v-for="(asItem, asIndex) in qsItem.content"
              :key="`content-${asIndex}`"
            >
              <p class="py-2 text-sm lg:text-base">
                <span v-if="qsItem.content.length > 1">{{ asIndex + 1 }}. </span>
                {{ asItem }}
              </p>
            </template>
          </div>
        </details>
      </template>
    </div>
  </section>
  <CommonDivider />
</template>

<script setup lang="ts">
const QUESTIONS = [
  {
    title: "Làm sao để đề xuất thêm tính năng cho đội phát triển?",
    content: [
      "Bạn có thể tham gia nhóm Telegram chính thức của chúng mình, mô tả chi tiết tính năng bạn muốn và cho biết tính năng đó giúp giải quyết vấn đề gì",
      "Bạn cũng có thể vào github/issues để gửi đề xuất tính năng mình muốn",
    ],
  },
  {
    title: "Làm sao để báo lỗi hoặc lỗ hổng mình gặp trong ứng dụng cho đội phát triển?",
    content: [
      "Nếu bạn phát hiện lỗi hoặc lỗ hổng trong ứng dụng, hãy tham gia nhóm Telegram chính thức của chúng mình, mô tả chi tiết kèm các bước tái hiện lỗi, tốt nhất là gửi kèm một video ngắn 🤪",
    ],
  },
  {
    title: "Làm sao để đóng góp mã nguồn cho Earthworm?",
    content: [
      "Chúng mình có hướng dẫn đóng góp mã nguồn đầy đủ, bạn có thể đọc qua trước (có liên kết ở chân trang)",
      "Ghé qua github/issues xem thử, hoặc tạo một issue dựa trên vấn đề bạn gặp khi sử dụng và tự thử sửa nhé",
    ],
  },
  {
    title: "Dự án Earthworm có hoàn toàn miễn phí không?",
    content: [
      "Không hoàn toàn miễn phí, vì muốn phát triển lâu dài thì thu phí là điều tất yếu. Trong tương lai sẽ áp dụng mô hình đăng ký gói, mang đến cho thành viên nhiều nội dung học và tính năng hơn",
    ],
  },
];
</script>

<style scoped>
.icon {
  transition: transform 0.5s ease;
}

details[open] .icon {
  transform: rotate(90deg);
}

.transition-max-height {
  max-height: 0;
  transition: max-height 0.5s ease-in-out;
}

details[open] .transition-max-height {
  max-height: 500px;
}
</style>
