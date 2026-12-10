<template>
  <div
    class="course-pack-card"
    @click="$emit('cardClick', coursePack)"
  >
    <figure class="relative aspect-video overflow-hidden">
      <img
        :src="coursePack.cover"
        :alt="coursePack.title"
        width="288"
        height="180"
        loading="lazy"
        class="inset-0 h-full w-full object-cover"
      />
    </figure>
    <div class="card-body">
      <h2 class="card-title line-clamp-2">{{ coursePack.title }}</h2>
      <p
        class="description-text"
        :title="coursePack.description"
      >
        {{ coursePack.description }}
      </p>
      <slot name="actions"></slot>
    </div>
  </div>
</template>

<script setup lang="ts">
interface Props {
  coursePack: {
    id: string;
    title: string;
    description: string;
    cover: string;
    isFree: boolean;
  };
}

defineProps<Props>();

defineEmits<{
  (e: "cardClick", coursePack: any): void;
}>();
</script>

<style scoped>
.course-pack-card {
  @apply flex cursor-pointer flex-col overflow-hidden rounded-md rounded-t-xl border bg-white transition-all duration-300 dark:border-gray-700 dark:bg-gray-900;
  @apply hover:text-purple-500 hover:shadow-even-lg hover:shadow-gray-300 hover:dark:text-purple-400 dark:hover:shadow-gray-500;
  width: 100%;
  max-width: 100%; /* Cho thẻ chiếm hết chiều rộng trên di động */
  height: 100%;
}

.card-body {
  padding: 1rem;
  display: flex;
  flex-direction: column;
  flex-grow: 1;
}

.card-title {
  @apply text-lg font-semibold leading-snug;
  flex-grow: 0;
}

.description-text {
  @apply my-2 line-clamp-2 text-sm text-gray-500;
  flex-grow: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  position: relative;
}

@media (hover: hover) {
  .description-text:hover::after {
    content: attr(title);
    position: absolute;
    left: 0;
    top: 100%;
    z-index: 10;
    background: white;
    padding: 5px;
    border: 1px solid #ddd;
    border-radius: 4px;
    white-space: normal;
    word-wrap: break-word;
    max-width: 300px;
    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
  }
}

/* 暗色模式适配 */
@media (prefers-color-scheme: dark) {
  .description-text:hover::after {
    background: #1a202c;
    border-color: #4a5568;
    color: white;
  }
}

/* 移动端适配 */
@media (max-width: 640px) {
  .course-pack-card {
    max-width: 100%; /* Đảm bảo chiếm hết chiều rộng trên màn hình nhỏ */
  }

  .card-body {
    padding: 0.75rem; /* Giảm nhẹ khoảng đệm bên trong */
  }

  .card-title {
    @apply text-base; /* Giảm cỡ chữ tiêu đề */
  }

  .description-text {
    @apply text-xs; /* Giảm cỡ chữ mô tả */
  }
}
</style>
