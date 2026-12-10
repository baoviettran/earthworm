<template>
  <div
    class="mt-16 w-full flex-col"
    id="what"
  >
    <CommonTitle
      title="What is Earthworm?"
      :description="['An open-source, collaborative, user-friendly English learning tool.']"
    />
    <section class="flex w-full justify-around py-8">
      <div
        class="flex h-[360px] w-[45%] flex-shrink-0 items-center justify-center rounded-2xl border border-gray-700 bg-[#111128]"
      >
        <div
          class="hide-scrollbar h-[96%] w-[97%] overflow-y-auto overflow-x-hidden rounded-xl border border-gray-700 bg-[#17172e] px-5 py-4"
        >
          <h2 class="mb-3 rounded-lg bg-[#232339] py-4 text-center text-xl font-bold">Bắt đầu nhanh</h2>
          <h3 class="pb-2 text-base font-semibold">Trang hiện tại</h3>
          <p class="py-1">
            Bấm nút
            <span
              class="mx-1 inline-block rounded-lg border border-solid border-fuchsia-300 px-1 text-fuchsia-300"
              >Get Started</span
            >
            <span class="text-gray-500">(hoặc phím tắt Enter ⏎)</span>
            để bắt đầu bài học đầu tiên của bạn!
          </p>
          <h3 class="py-2 text-base font-semibold">Trang làm bài</h3>
          <p class="py-1 leading-7">
            Khi thấy
            <span class="text-fuchsia-500">gạch chân màu tím</span>
            sáng lên, hãy gõ từ, nhấn phím cách
            <span class="text-gray-500">（Space ␣）</span>
            để chuyển sang từ tiếp theo, gõ xong thì nhấn phím Enter
            <span class="text-gray-500">（Enter ⏎）</span>
            để nộp câu trả lời
          </p>
          <p class="py-1 leading-7">
            Sau khi nộp, nếu xuất hiện
            <span class="text-red-500">màu đỏ</span>
            ở từ và gạch chân, nghĩa là các từ đó còn lỗi cần sửa, lúc này bạn có thể nhấn phím cách
            <span class="text-gray-500">（Space ␣）</span>
            để nhảy nhanh tới từ sai đầu tiên và xoá nó, sửa xong thì nhấn phím cách lần nữa để tới từ sai tiếp theo
          </p>
          <p class="py-1 leading-7">
            Nếu thấy từ sai trước đó chưa sửa đúng, bạn có thể nhấn phím xoá lùi
            <span class="text-gray-500">（Backspace ⌫）</span>
            để quay lại từ sai trước đó, khi đã sửa hết các từ sai thì nhấn Enter để nộp là xong
          </p>
          <p class="py-1 leading-7">
            Khi đúng, trang đáp án sẽ hiện ra, đồng thời phát âm thanh của câu để giúp bạn ghi nhớ.
          </p>
          <h3 class="py-2 text-base font-semibold">Mẹo làm bài</h3>
          <p class="py-1 leading-7">
            Các nút trên bảng gợi ý ở phía dưới
            <a
              class="ml-1 text-[#3498db] hover:text-theme-dark"
              href="https://www.bilibili.com/video/BV1py421q7Mp/"
            >
              👉 Bấm vào đây để tìm hiểu nhanh trong một phút</a
            >
          </p>
          <p class="p-1">
            <button class="instruction-btn">⌃ Ctrl+'</button>
            <span class="text-gray-500">(hoặc phím tắt Ctrl+')</span>
            phát âm thanh của câu
          </p>
          <p class="p-1">
            <button class="instruction-btn">⌃ Ctrl+;</button>
            <span class="text-gray-500">(hoặc phím tắt Ctrl+;)</span>
            hiện đáp án
          </p>
          <h3 class="py-2 text-base font-semibold">Trang đáp án</h3>
          <p class="py-1 leading-7">Các nút bên dưới đáp án</p>
          <p class="py-1">
            <button class="instruction-btn">again</button>
            <span class="text-gray-500">(hoặc phím tắt Ctrl+;)</span>
            làm lại thêm tỷ lần, sao mà không thuộc được!
          </p>
          <p class="py-1">
            <button class="instruction-btn">next</button>
            <span class="text-gray-500">(hoặc phím tắt Enter)</span>
            câu tiếp theo, lao lên chiếm top bảng xếp hạng nào! 🏄‍♂️
          </p>

          <h2 class="py-4 text-xl font-bold">Trợ giúp</h2>
          <h3 class="pb-2 text-base font-semibold">Trang bài học</h3>
          <p class="py-1 leading-7">
            Nếu gạch chân toàn màu xám, không có
            <span class="text-fuchsia-500">màu tím</span>
            sáng lên thì sẽ không gõ được, bạn chịu khó di chuột và bấm vào ô nhập để chọn nó nha~
          </p>
          <h3 class="py-2 text-base font-semibold">Trang cài đặt người dùng</h3>
          <p class="py-1 leading-7">
            Bấm biểu tượng ở góc trên bên phải để vào User Info
            rồi chuyển sang trang cài đặt, tuỳ chỉnh phím tắt bạn thích, bạn cũng có thể bật/tắt tự động phát âm thanh, cố định độ dài gạch chân, nộp bằng phím cách, v.v... Sẽ còn nhiều cài đặt cá nhân khác được cập nhật liên tục
            😊
            <i
              class="mx-2 inline h-8 w-1 animate-wink bg-slate-900 p-[2px] text-sm dark:bg-white"
            ></i>
          </p>
        </div>
      </div>
      <div
        class="flex h-[360px] w-[45%] flex-shrink-0 items-center justify-center rounded-2xl border border-gray-700 bg-[#111128]"
      >
        <div
          class="hide-scrollbar h-[96%] w-[97%] overflow-y-auto overflow-x-hidden rounded-xl border border-gray-700 bg-[#17172e] px-5 py-4"
        >
          <h2 class="mb-3 rounded-lg bg-[#232339] py-4 text-center text-xl font-bold">
            Nguyên lý học: luyện tiếng Anh bằng cách ghép từ thành câu 😄
          </h2>
          <h3 class="pb-2 text-base font-semibold">Lấy câu làm trọng tâm</h3>
          <p class="py-1">Mỗi câu đều có từ vựng/cụm từ/ngữ pháp, nên khi học được một câu, bạn có thể diễn đạt rõ ràng.</p>
          <h3 class="py-2 text-base font-semibold">Chia nhỏ nhiệm vụ</h3>
          <p class="py-1 leading-7">Chia một câu dài và khó thành từng đơn vị nhỏ (từ/cụm từ)</p>
          <h3 class="py-2 text-base font-semibold">Lặp lại</h3>
          <p class="py-1 leading-7">Lặp lại liên tục để tạo trí nhớ cơ bắp</p>
          <h3 class="py-2 text-base font-semibold">i+1</h3>
          <p class="py-1 leading-7">Tăng độ khó từ từ, bắt đầu từ mẫu câu đơn giản nhất rồi đến những khái niệm phong phú hơn</p>
          <h3 class="pb-2 text-base font-semibold">Phản hồi tích cực đến nhanh</h3>
          <p class="py-1 leading-7">
            Khi tự viết được câu dài và khó, bạn sẽ thấy rất có thành tựu, nên càng học càng muốn học. Phá vỡ cách học tiếng Anh truyền thống và cực kỳ khổ sở
            — học thuộc từ vựng (còn nhớ abandon không? oh không, giờ là aback rồi)
          </p>
        </div>
      </div>
    </section>
  </div>
  <CommonDivider />
</template>

<script setup lang="ts"></script>

<style scoped>
.hide-scrollbar::-webkit-scrollbar {
  display: none;
}

.hide-scrollbar::-webkit-scrollbar-track {
  background-color: transparent;
}

.hide-scrollbar::-webkit-scrollbar-thumb {
  background-color: transparent;
}
</style>
