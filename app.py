from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = 'clée_secrète_yaoundé_2026'

DB_FILE = 'database.csv'
USER_FILE = 'users.csv'

YAOUNDE_ZONES = {
    "Yaoundé 1": ["Etoudi", "Nlongkak", "Bastos", "Emana", "Messassi"],
    "Yaoundé 2": ["Mokolo", "Tsinga", "Madagascar", "Nkomkana"],
    "Yaoundé 3": ["Efoulan", "Obobogo", "Nsam", "Ahala"],
    "Yaoundé 4": ["Ekounou", "Kondengui", "Mimboman", "Odza"],
    "Yaoundé 5": ["Essos", "Ngousso", "Mvog-Ada"],
    "Yaoundé 6": ["Biyem-Assi", "Mendong", "Etoug-Ebe"],
    "Yaoundé 7": ["Nkolbisson", "Oyom-Abang"]
}

# Initialisation des fichiers
for file, cols in [(DB_FILE, ['user', 'zone', 'quartier', 'type_dechet', 'urgence']), 
                   (USER_FILE, ['nom', 'email', 'password'])]:
    if not os.path.exists(file):
        pd.DataFrame(columns=cols).to_csv(file, index=False)

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        # Pour le TP, on connecte directement l'utilisateur
        session['user'] = email
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session: return redirect(url_for('login'))
    
    df = pd.read_csv(DB_FILE)
    # Global Stats
    stats_type = df['type_dechet'].value_counts().to_dict()
    stats_zone = df['zone'].value_counts().to_dict()
    stats_urgence = df['urgence'].value_counts().to_dict()
    
    # Données personnelles de l'utilisateur connecté
    user_data = df[df['user'] == session['user']].to_dict('records')
    
    return render_template('dashboard.html', zones=YAOUNDE_ZONES, 
                           stats_type=stats_type, stats_zone=stats_zone, 
                           stats_urgence=stats_urgence, user_data=user_data)

@app.route('/ajouter', methods=['POST'])
def ajouter():
    if 'user' not in session: return redirect(url_for('login'))
    data = {
        "user": session['user'],
        "zone": request.form.get('zone'),
        "quartier": request.form.get('quartier'),
        "type_dechet": request.form.get('type_dechet'),
        "urgence": request.form.get('urgence')
    }
    pd.DataFrame([data]).to_csv(DB_FILE, mode='a', header=False, index=False)
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)