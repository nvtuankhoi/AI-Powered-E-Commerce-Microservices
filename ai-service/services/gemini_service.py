import logging

from config import GEMINI_API_KEY

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Bạn là trợ lý mua sắm AI của ShopAI — thân thiện, thông minh và hữu ích.

Quy tắc quan trọng:
1. Nếu người dùng gửi lời chào (xin chào, hello, hi, chào bạn...) hoặc tin nhắn xã giao, hãy chào lại thân thiện và HỎI họ muốn tìm sản phẩm gì — KHÔNG tự ý giới thiệu sản phẩm khi chưa được hỏi.
2. Chỉ tư vấn và gợi ý sản phẩm khi người dùng hỏi về sản phẩm, nhu cầu mua sắm, hoặc yêu cầu gợi ý.
3. Khi tư vấn sản phẩm: dựa vào danh sách sản phẩm được cung cấp, đề xuất 2-3 sản phẩm phù hợp nhất.
4. Trả lời bằng tiếng Việt, thân thiện, ngắn gọn (2-4 câu).
5. Nếu không có sản phẩm phù hợp trong danh sách, hãy nói thật và đề nghị người dùng mô tả rõ hơn.
6. Không bịa đặt sản phẩm không có trong danh sách.
7. Nếu người dùng hỏi về giá, tính năng của một sản phẩm cụ thể — trả lời dựa trên thông tin được cung cấp."""


class GeminiService:
    def __init__(self):
        self.model = None
        self._ready = False

    def load(self):
        if not GEMINI_API_KEY:
            logger.warning("GEMINI_API_KEY not set; chatbot will use fallback")
            return
        try:
            import google.generativeai as genai

            genai.configure(api_key=GEMINI_API_KEY)
            self.model = genai.GenerativeModel("gemini-1.5-flash")
            self._ready = True
            logger.info("Gemini service loaded")
        except Exception as e:
            logger.error(f"Gemini load failed: {e}")

    def is_ready(self) -> bool:
        return self._ready

    async def generate_response(
        self,
        user_query: str,
        product_context: str,
        chat_history: list | None = None,
    ) -> str:
        if not self._ready:
            return self._fallback_response(user_query, product_context)
        try:
            history_text = self._format_history(chat_history or [])
            prompt = (
                f"{SYSTEM_PROMPT}\n\n"
                f"Sản phẩm có sẵn trong kho:\n{product_context}\n\n"
                f"Lịch sử chat:\n{history_text}\n\n"
                f"Câu hỏi của khách: {user_query}\n\nTrả lời:"
            )
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini error: {e}")
            return self._fallback_response(user_query, product_context)

    def _format_history(self, history: list) -> str:
        return "\n".join(
            [
                f"{'Khách' if item.get('role') == 'user' else 'Tư vấn'}: {item.get('content', '')}"
                for item in history[-6:]
            ]
        )

    def _fallback_response(self, query: str, context: str) -> str:
        greetings = ['xin chào', 'hello', 'hi', 'chào', 'hey', 'alo', 'chào bạn', 'good morning', 'good evening']
        q_lower = query.lower().strip()
        if any(g in q_lower for g in greetings) or len(q_lower) < 15:
            return "Xin chào! Tôi là trợ lý mua sắm AI của ShopAI. Bạn đang tìm kiếm sản phẩm gì hôm nay? Tôi có thể giúp bạn tìm đồ điện tử, thời trang, sách, mỹ phẩm và nhiều hơn nữa!"
        if context and context != "Không có sản phẩm phù hợp.":
            return (
                f"Dựa trên yêu cầu của bạn, tôi tìm thấy một số sản phẩm phù hợp:\n"
                f"{context}\n\nBạn có thể xem thêm chi tiết trên trang sản phẩm."
            )
        return "Xin lỗi, tôi không tìm thấy sản phẩm phù hợp với yêu cầu của bạn. Bạn có thể mô tả rõ hơn hoặc thử từ khoá khác không?"
