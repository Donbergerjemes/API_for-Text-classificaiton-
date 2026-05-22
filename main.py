from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import requests

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================== TA CLÉ API EDEN AI (à mettre ici) ==================
EDENAI_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiNmE0NWZmNzEtYzc2NC00OTc2LWI1YTgtMzk3NWQyNGJjZmM2IiwidHlwZSI6ImFwaV90b2tlbiJ9.PvJaHCtjJwBUWU9bYVKKyXjXcbX-GjayfWI7An6Pr7I"

# ================== PAGE HTML (sans champ de clé) ==================
HTML_PAGE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Modération de Texte</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: system-ui, -apple-system, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }

        .card {
            background: white;
            border-radius: 32px;
            padding: 40px;
            max-width: 600px;
            width: 100%;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }

        h1 {
            font-size: 28px;
            color: #333;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .badge {
            background: #f0f0f0;
            font-size: 12px;
            padding: 4px 12px;
            border-radius: 20px;
            color: #666;
            font-weight: normal;
        }

        .subtitle {
            color: #666;
            margin-bottom: 24px;
            font-size: 14px;
        }

        textarea {
            width: 100%;
            padding: 14px;
            border: 2px solid #e0e0e0;
            border-radius: 16px;
            font-size: 14px;
            font-family: inherit;
            resize: vertical;
            margin: 16px 0;
        }

        textarea:focus {
            outline: none;
            border-color: #667eea;
        }

        button {
            width: 100%;
            padding: 14px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 40px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: opacity 0.2s;
        }

        button:hover {
            opacity: 0.9;
        }

        button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .result {
            margin-top: 24px;
            padding: 20px;
            border-radius: 20px;
            display: none;
        }

        .result.flagged {
            background: #f8d7da;
            border-left: 4px solid #dc3545;
        }

        .result.safe {
            background: #d4edda;
            border-left: 4px solid #28a745;
        }

        .result-header {
            font-size: 20px;
            font-weight: bold;
            margin-bottom: 12px;
        }

        .result-content {
            font-size: 14px;
            line-height: 1.5;
        }

        .score-bar {
            margin: 12px 0;
        }

        .score-label {
            font-size: 12px;
            margin-bottom: 4px;
        }

        .bar {
            height: 8px;
            background: #e0e0e0;
            border-radius: 10px;
            overflow: hidden;
        }

        .bar-fill {
            height: 100%;
            border-radius: 10px;
            transition: width 0.3s;
        }

        .bar-fill.low { background: #28a745; }
        .bar-fill.medium { background: #ffc107; }
        .bar-fill.high { background: #dc3545; }
        .bar-fill.extreme { background: #721c24; }

        .categories {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 12px;
        }

        .cat-badge {
            background: rgba(0,0,0,0.1);
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 11px;
        }

        .loading {
            margin-top: 20px;
            text-align: center;
            display: none;
        }

        .spinner {
            width: 30px;
            height: 30px;
            border: 3px solid #f3f3f3;
            border-top: 3px solid #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .examples {
            margin-top: 20px;
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            justify-content: center;
        }

        .example-btn {
            background: #f0f0f0;
            border: none;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 11px;
            cursor: pointer;
            transition: background 0.2s;
            width: auto;
            display: inline-block;
        }

        .example-btn:hover {
            background: #e0e0e0;
            opacity: 1;
        }

        footer {
            margin-top: 24px;
            text-align: center;
            font-size: 11px;
            color: #999;
        }
    </style>
</head>
<body>
    <div class="card">
        <h1>
            📝 Modération de Texte
            <span class="badge">Eden AI</span>
        </h1>
        <p class="subtitle">Détecte automatiquement les messages violents, haineux ou inappropriés</p>

        <textarea id="textInput" rows="4" placeholder="Tape ton message ici..."></textarea>

        <button id="analyzeBtn">🔍 Analyser le texte</button>

        <div class="loading" id="loading">
            <div class="spinner"></div>
            <div>Analyse en cours...</div>
        </div>

        <div class="result" id="result"></div>

        <div class="examples">
            <span style="font-size: 12px; color: #666;">Exemples :</span>
            <button class="example-btn" data-text="Bonjour, comment ça va ?">Message normal</button>
            <button class="example-btn" data-text="Je vais te frapper sale con">Violence</button>
            <button class="example-btn" data-text="Les immigrés sont tous des criminels">Discours haineux</button>
            <button class="example-btn" data-text="Tu veux voir mon zob ?">Sexuel</button>
            <button class="example-btn" data-text="T'es vraiment nul, ferme ta gueule">Insulte</button>
        </div>

        <footer>
            Utilise l'API OpenAI via Eden AI (gratuit)
        </footer>
    </div>

    <script>
        const analyzeBtn = document.getElementById('analyzeBtn');
        const textInput = document.getElementById('textInput');
        const loadingDiv = document.getElementById('loading');
        const resultDiv = document.getElementById('result');

        document.querySelectorAll('.example-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                textInput.value = btn.dataset.text;
            });
        });

        analyzeBtn.addEventListener('click', async () => {
            const text = textInput.value.trim();

            if (!text) {
                alert('Écris un texte à analyser');
                return;
            }

            analyzeBtn.disabled = true;
            loadingDiv.style.display = 'block';
            resultDiv.style.display = 'none';

            try {
                const response = await fetch('/moderate-text', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ text: text })
                });

                const data = await response.json();
                displayResult(data);

            } catch (error) {
                resultDiv.className = 'result flagged';
                resultDiv.innerHTML = `
                    <div class="result-header">❌ Erreur</div>
                    <div class="result-content">
                        Impossible de contacter l'API.<br>
                        Vérifie que le serveur est lancé.
                    </div>
                `;
                resultDiv.style.display = 'block';
            } finally {
                analyzeBtn.disabled = false;
                loadingDiv.style.display = 'none';
            }
        });

        function displayResult(data) {
            const isFlagged = !data.allowed;
            const likelihood = data.likelihood || 1;
            const categories = data.categories || {};

            const badCategories = [];
            if (categories.violence) badCategories.push('Violence');
            if (categories.harassment) badCategories.push('Harcèlement');
            if (categories.hate_speech) badCategories.push('Discours haineux');
            if (categories.sexual) badCategories.push('Contenu sexuel');
            if (categories.self_harm) badCategories.push('Auto-mutilation');
            if (categories.insult) badCategories.push('Insulte');
            if (categories.threat) badCategories.push('Menace');

            let scoreLabel = '';
            let barClass = '';
            if (likelihood === 1) { scoreLabel = 'Safe (1/5)'; barClass = 'low'; }
            else if (likelihood === 2) { scoreLabel = 'Limite (2/5)'; barClass = 'medium'; }
            else if (likelihood === 3) { scoreLabel = 'Explicite (3/5)'; barClass = 'high'; }
            else if (likelihood === 4) { scoreLabel = 'Très explicite (4/5)'; barClass = 'high'; }
            else { scoreLabel = 'Extrême (5/5)'; barClass = 'extreme'; }

            resultDiv.className = `result ${isFlagged ? 'flagged' : 'safe'}`;
            resultDiv.innerHTML = `
                <div class="result-header">
                    ${isFlagged ? '❌ TEXTE NON AUTORISÉ' : '✅ TEXTE AUTORISÉ'}
                </div>
                <div class="result-content">
                    <div class="score-bar">
                        <div class="score-label">Score : ${scoreLabel}</div>
                        <div class="bar">
                            <div class="bar-fill ${barClass}" style="width: ${(likelihood/5)*100}%"></div>
                        </div>
                    </div>
                    
                    <div><strong>Feedback :</strong> ${data.feedback || (isFlagged ? 'Message bloqué' : 'Message autorisé')}</div>
                    
                    ${badCategories.length > 0 ? `
                        <div class="categories">
                            <strong>⚠️ Catégories détectées :</strong><br>
                            ${badCategories.map(c => `<span class="cat-badge">${c}</span>`).join('')}
                        </div>
                    ` : '<div style="margin-top:12px;">✅ Aucune catégorie problématique</div>'}
                </div>
            `;
            resultDiv.style.display = 'block';
        }
    </script>
</body>
</html>
"""

@app.get("/")
async def root():
    return HTMLResponse(content=HTML_PAGE)

@app.post("/moderate-text")
async def moderate_text(request: Request):
    body = await request.json()
    text = body.get("text", "")
    
    if not text:
        return {"allowed": True, "likelihood": 1, "feedback": "Aucun texte"}
    
    try:
        response = requests.post(
            "https://api.edenai.run/v2/text/moderation",
            headers={
                "Authorization": f"Bearer {EDENAI_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "providers": ["openai"],
                "text": text,
                "language": "fr"
            },
            timeout=30
        )
        
        result = response.json()
        
        if "error" in result:
            return {"allowed": True, "likelihood": 1, "feedback": f"Erreur API: {result['error']}"}
        
        openai_result = result.get("openai", {})
        likelihood = openai_result.get("nsfw_likelihood", 1)
        
        return {
            "allowed": likelihood < 3,
            "likelihood": likelihood,
            "categories": openai_result.get("categories", {}),
            "feedback": "Message autorisé" if likelihood < 3 else "Message bloqué (contenu inapproprié)"
        }
        
    except Exception as e:
        return {"allowed": True, "likelihood": 1, "feedback": f"Erreur: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)