"""
文档总结 API — MVP 版本

POST /api/summary
Body: {"source_id": "<source-uuid>"}
Response: {"summary": "...", "source_id": "..."}
"""
from flask import jsonify, request

from application.core.settings import settings
from application.llm.llm_creator import LLMCreator
from application.vectorstore.vector_creator import VectorCreator


def register_summary_routes(app):
    """注册文档总结路由到 Flask 应用"""

    @app.route("/api/summary", methods=["POST"])
    def summarize_document():
        data = request.get_json(silent=True) or {}
        source_id = data.get("source_id", "").strip()

        if not source_id:
            return jsonify({"error": "请提供 source_id"}), 400

        try:
            # 从向量库获取文档的全部 chunks
            docsearch = VectorCreator.create_vectorstore(
                settings.VECTOR_STORE, source_id, settings.EMBEDDINGS_KEY
            )
            all_chunks = docsearch.search(" ", k=50)

            # 提取文本，去重
            seen = set()
            texts = []
            for c in all_chunks:
                if hasattr(c, "page_content"):
                    text = c.page_content
                elif isinstance(c, dict):
                    text = c.get("text", c.get("page_content", ""))
                else:
                    text = str(c)

                if text and text not in seen:
                    seen.add(text)
                    texts.append(text)

            if not texts:
                return jsonify({"error": "未找到文档内容，请确认文档已完成处理"}), 404

            full_text = "\n\n".join(texts)[:12000]  # 截断到 12000 字符

            # 调用 LLM 生成总结
            llm = LLMCreator.create_llm(
                settings.LLM_PROVIDER,
                api_key=settings.API_KEY,
                user_api_key=None,
                decoded_token=None,
            )

            prompt = f"""请对以下文档内容生成结构化总结，使用中文回答：

{full_text}

请严格按以下格式输出：

## 📄 文档摘要
（150-200字概括文档核心内容）

## 🎯 核心观点
- 观点1
- 观点2
- 观点3
（列出3-5个最重要的观点）

## 🔧 技术要点
（如果文档包含技术内容，列出关键技术点；如果没有，写"本文档不涉及技术内容"）

## ❓ 关键问题
（文档中涉及的主要问题或注意事项；如果文档是说明/制度类，列出需要关注的重点）
"""

            summary = llm.gen(
                model=settings.LLM_NAME,
                messages=[{"role": "user", "content": prompt}],
            )

            return jsonify({"summary": summary, "source_id": source_id})

        except Exception as e:
            return jsonify({"error": f"总结生成失败: {str(e)}"}), 500
