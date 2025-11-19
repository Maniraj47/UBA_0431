const API_KEY = "1234";
const API_URL = "http://localhost:8000";

// Load Knowledge Base
async function loadKB() {
    const text = document.getElementById('kb-text').value;
    const statusDiv = document.getElementById('kb-status');
    
    if (!text.trim()) {
        showStatus('Please enter some facts or rules!', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/load_kb`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${API_KEY}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showStatus(`✅ Loaded ${data.facts} facts and ${data.rules} rules successfully!`, 'success');
        } else {
            showStatus(`❌ Error: ${data.detail}`, 'error');
        }
    } catch (error) {
        showStatus(`❌ Network error: ${error.message}`, 'error');
    }
}

// Ask Question
async function askQuestion() {
    const question = document.getElementById('question').value;
    const useLLM = document.getElementById('use-llm').checked;
    const answerSection = document.getElementById('answer-section');
    const answerContent = document.getElementById('answer-content');
    
    if (!question.trim()) {
        alert('Please enter a question!');
        return;
    }
    
    answerContent.innerHTML = '<p>🔄 Processing your question...</p>';
    answerSection.style.display = 'block';
    
    try {
        const response = await fetch(`${API_URL}/ask`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${API_KEY}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                question, 
                use_llm: useLLM,
                max_solutions: 10
            })
        });
        
        const data = await response.json();
        displayAnswer(data);
    } catch (error) {
        answerContent.innerHTML = `<p class="error">❌ Network error: ${error.message}</p>`;
    }
}

// Display Answer
function displayAnswer(data) {
    const answerContent = document.getElementById('answer-content');
    
    if (data.error) {
        answerContent.innerHTML = `<p class="error">❌ ${data.error}</p>`;
        return;
    }
    
    if (!data.answers || data.answers.length === 0) {
        answerContent.innerHTML = `
            <p><strong>Question:</strong> ${data.question}</p>
            <p><strong>Candidates:</strong> ${data.candidates ? data.candidates.join(', ') : 'None'}</p>
            <p class="error">❌ No answers found.</p>
        `;
        return;
    }
    
    let html = `<p><strong>📝 Question:</strong> ${data.question}</p>`;
    html += `<p><strong>🔍 Queries:</strong> ${data.candidates.join(', ')}</p>`;
    html += `<p><strong>✅ Found ${data.answers.length} answer(s):</strong></p>`;
    
    data.answers.forEach((answer, index) => {
        html += `<div class="answer-card">`;
        html += `<p><strong>Answer ${index + 1}:</strong> ${answer.answer_text || 'True'}</p>`;
        
        if (answer.substitution && Object.keys(answer.substitution).length > 0) {
            html += `<p><strong>Substitution:</strong> ${JSON.stringify(answer.substitution)}</p>`;
        }
        
        if (answer.proof && answer.proof.length > 0) {
            html += `<div class="proof-chain"><strong>Proof Chain:</strong>`;
            answer.proof.forEach((step, i) => {
                html += `<div class="proof-step">${i + 1}. ${step}</div>`;
            });
            html += `</div>`;
        }
        
        html += `</div>`;
    });
    
    answerContent.innerHTML = html;
}

// View Knowledge Base
async function viewKB() {
    const kbDisplay = document.getElementById('kb-display');
    kbDisplay.innerHTML = '<p>🔄 Loading knowledge base...</p>'; 
    
    try {
        const response = await fetch(`${API_URL}/kb`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${API_KEY}`
            }
        });
        
        const data = await response.json();
        
        let html = '<div class="kb-facts"><h4>📌 Facts:</h4>';
        if (data.facts && data.facts.length > 0) {
            data.facts.forEach(fact => {
                html += `<div class="kb-item">${fact}</div>`;
            });
        } else {
            html += '<p>No facts loaded.</p>';
        }
        html += '</div>';
        
        html += '<div class="kb-rules"><h4>📋 Rules:</h4>';
        if (data.rules && data.rules.length > 0) {
            data.rules.forEach(rule => {
                html += `<div class="kb-item">${rule}</div>`;
            });
        } else {
            html += '<p>No rules loaded.</p>';
        }
        html += '</div>';
        
        kbDisplay.innerHTML = html;
    } catch (error) {
        kbDisplay.innerHTML = `<p class="error">❌ Error: ${error.message}</p>`;
    }
}

// Set example question
function setQuestion(question) {
    document.getElementById('question').value = question;
}

// Show status message
function showStatus(message, type) {
    const statusDiv = document.getElementById('kb-status');
    statusDiv.textContent = message;
    statusDiv.className = `status ${type}`;
    
    setTimeout(() => {
        statusDiv.style.display = 'none';
    }, 5000);
}

// Allow Enter key to submit question
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('question').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            askQuestion();
        }
    });
});
