from flask import Flask, request, render_template_string
from nlp_utils import classify_intent, answer_question, summarize_text, extract_entities
from quiz_gen import generate_quiz
import requests

app = Flask(__name__)

# Simple HTML template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><title>IVSA - Virtual Study Assistant</title></head>
<body>
    <h1>Intelligent Virtual Study Assistant</h1>
    <form method="POST">
        <label>Enter your query:</label><br>
        <input type="text" name="query" size="50"><br><br>
        <input type="submit" value="Submit">
    </form>
    {% if response %}
    <h2>Response:</h2>
    <p>{{ response }}</p>
    {% endif %}
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def home():
    response = None
    if request.method == 'POST':
        query = request.form['query']
        intent = classify_intent(query)
        
        if intent == 'explain':
            # Fetch context from Wikipedia API
            try:
                wiki_response = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{query.split()[-1]}")
                context = wiki_response.json().get('extract', 'No info found.')
            except:
                context = "Machine learning is a subset of AI."
            response = answer_question(query, context)
        elif intent == 'summarize':
            text = query.replace('Summarize:', '').strip()
            response = summarize_text(text)
        elif intent == 'quiz':
            topic = query.replace('Generate quiz on', '').strip()
            response = generate_quiz(topic)
        else:
            response = "Sorry, I didn't understand. Try 'Explain AI' or 'Summarize: [text]'."
    
    return render_template_string(HTML_TEMPLATE, response=response)

if __name__ == '__main__':
    app.run(debug=True)
