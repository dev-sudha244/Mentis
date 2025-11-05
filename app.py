import streamlit as st
import streamlit.components.v1 as components
import google.generativeai as genai
from PyPDF2 import PdfReader


API_KEY = ""  


def configure_genai():
    if not API_KEY:
        st.error("API Key is missing.")
        return False
    try:
        genai.configure(api_key=API_KEY)
        return True
    except Exception as e:
        st.error(f"Error configuring Gemini: {str(e)}")
        return False

def extract_text_from_pdf(pdf_file):
    try:
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        if not text.strip():
            st.warning("No text extracted. PDF may be scanned or image-based.")
            return None
        return text.strip()
    except Exception as e:
        st.error(f"Error reading PDF: {str(e)}")
        return None


def create_mindmap_markdown(text):
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        max_chars = 30000
        if len(text) > max_chars:
            text = text[:max_chars] + "..."
            st.warning(f"Text truncated to {max_chars} characters.")
        prompt = f"""
        Create a hierarchical markdown mindmap from the following text.
        Use markdown headings (#, ##, ###) and bullet points.
        Focus on main concepts and relationships.

        Format example:
        # Main Topic
        ## Subtopic
        ### Detail
        - Point 1
        - Point 2

        Text to analyze:
        {text}

        Respond only with the markdown mindmap.
        """
        response = model.generate_content(prompt)
        if not response.text or not response.text.strip():
            st.error("Empty response from Gemini.")
            return None
        return response.text.strip()
    except Exception as e:
        st.error(f"Error generating mindmap: {str(e)}")
        return None


def create_markmap_html(markdown_content):
    markdown_content = markdown_content.replace('`', '\\`').replace('${', '\\${')
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>#mindmap {{ width: 100%; height: 600px; }}</style>
        <script src="https://cdn.jsdelivr.net/npm/d3@6"></script>
        <script src="https://cdn.jsdelivr.net/npm/markmap-view"></script>
        <script src="https://cdn.jsdelivr.net/npm/markmap-lib@0.14.3/dist/browser/index.min.js"></script>
    </head>
    <body>
        <svg id="mindmap"></svg>
        <script>
            window.onload = async () => {{
                const markdown = `{markdown_content}`;
                const transformer = new markmap.Transformer();
                const {{root}} = transformer.transform(markdown);
                const mm = new markmap.Markmap(document.querySelector('#mindmap'), {{
                    maxWidth: 300,
                    color: (node) => ['#2196f3','#4caf50','#ff9800','#f44336'][node.depth % 4],
                    paddingX: 16,
                    autoFit: true,
                    initialExpandLevel: 2,
                    duration: 500,
                }});
                mm.setData(root);
                mm.fit();
            }};
        </script>
    </body>
    </html>
    """
    return html


def main():
    st.set_page_config(layout="wide", page_title="SID.AI PDF Summarizer", page_icon="📚")
    st.title("🤯Mentis")

    if not configure_genai():
        return

    left, middle, right = st.columns([1, 2, 1])

   
    with left:
        st.header("📂 Source Panel")
        uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
        st.selectbox("📁 Choose Existing PDF", ["-- Select --", "Neural_Networks.pdf", "CRM_Proposal.pdf"])
        style = st.selectbox("🧪 Style", ["Coding", "Mathematical", "Conceptual", "Bullet Points", "Paragraph-wise"])
        depth = st.selectbox("🧠 Depth", ["Friendly", "Basic", "Intermediate", "Advanced", "Hardcoded Terms"])
        length = st.selectbox("📏 Length", ["Short", "Medium", "Long"])
        format = st.selectbox("📋 Format", ["Plain Text", "Markdown", "LaTeX"])
        audience = st.selectbox("🎓 Audience", ["School Student", "Engineering Student", "Researcher", "General Reader"])
        tone = st.selectbox("🎨 Tone", ["Neutral", "Encouraging", "Humorous", "Formal", "Casual"])

  
    with middle:
        st.header("📄 PDF Viewer & Summary")
        if uploaded_file:
            text = extract_text_from_pdf(uploaded_file)
            if text:
                st.info(f"Extracted {len(text)} characters.")
                if st.button("✨ Generate Summary"):
                    st.toast("Generating summary...")
                    st.balloons()
                    st.subheader("📝 Summary")
                    st.write(text[:1000] + "...")  # Placeholder for actual summary

    
    with right:
        st.header("🧰 Tools")
        if uploaded_file:
            if st.button("🧠 Generate Mindmap"):
                with st.spinner("🔄 Generating mindmap..."):
                    text = extract_text_from_pdf(uploaded_file)
                    markdown_content = create_mindmap_markdown(text)
                    if markdown_content:
                        tab1, tab2 = st.tabs(["📊 Mindmap", "📝 Markdown"])
                        with tab1:
                            st.subheader("Interactive Mindmap")
                            html = create_markmap_html(markdown_content)
                            components.html(html, height=700, scrolling=True)
                        with tab2:
                            st.subheader("Generated Markdown")
                            st.text_area("Markdown", markdown_content, height=400)
                            st.download_button("⬇️ Download Markdown", markdown_content, "mindmap.md", "text/markdown")

if __name__ == "__main__":
    main()