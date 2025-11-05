

import google.generativeai as genai
from PyPDF2 import PdfReader

# 🔑 Gemini API Key
API_KEY = "# Replace with your actual key"  
# 🔧 Configure Gemini
def configure_genai():
    if not API_KEY:
        raise ValueError("API Key is missing.")
    genai.configure(api_key=API_KEY)

# 📄 Extract text from PDF
def extract_text_from_pdf(file_path):
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        if not text.strip():
            return None
        return text.strip()
    except Exception as e:
        raise RuntimeError(f"Error reading PDF: {str(e)}")

# 🧠 Generate mindmap markdown
def create_mindmap_markdown(text):
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        max_chars = 30000
        if len(text) > max_chars:
            text = text[:max_chars] + "..."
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
        return response.text.strip() if response.text else None
    except Exception as e:
        raise RuntimeError(f"Error generating mindmap: {str(e)}")

# 🌐 Create Markmap HTML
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