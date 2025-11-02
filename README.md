
# CINEMIND 
Progetto sviluppato per il corso di **Ingegneria della Conoscenza** presso Università degli
Studi di Bari, composto da tre moduli principali:

1. **Apprendimento supervisionato**
2. **Knowledge Base in Prolog**
3. **Ontologia OWL**

L’obiettivo è fornire un sistema interattivo che permetta di:

* Predire la popolarità di un nuovo film tramite modelli di Machine Learning.
* Interrogare una knowledge base logica per raccomandazioni esplicabili.
* Effettuare ragionamento semantico tramite un'ontologia del dominio cinematografico.
* 

---

## Eseguire CineMind con Docker
Se non si vuole installare il progetto in locale usando editor come PyCharm o VisualStudioCode  
si può usare l'immagine docker  che ho pubblicato su Dockerhub usando questo comando:
```powershell
docker run -it --rm --name cinemind-app scapone7/cinemind
```  


---

## 📁 Struttura del progetto

```
ICON-2025
│
├── Documentazione/
│   └── Documentazione.docx     # Relazione del progetto
│
├── src/
│   ├── dataset_rotten_tomatoes/
│   │   └── movie_clean.csv     # Dataset principale
│   │
│   ├── exploring_dataset/      # Script per preprocessing ed esplorazione dati
│   │   ├── explore_movie.py
│   │   └── movie_clean.py
│   │
│   ├── knowledge_base/         # Modulo Prolog + integrazione Python
│   │   ├── cine_kb.pl          # Base di conoscenza in Prolog
│   │   ├── generate_kb.py      # Generazione automatica KB dal dataset
│   │   ├── movie_recommender.py# Sistema di raccomandazione basato su regole
│   │   └── console_interattiva.py
│   │
│   ├── ontologia/              # Modulo per l’ontologia OWL
│   │   ├── crea_ontologia.py
│   │   ├── interroga_ontologia.py
│   │   └── scrivi_ontologia.py
│   │
│   └── supervised/             # Modulo Machine Learning
│       ├── catboost_supervised.py
│       ├── catboost_for_user.py
│       ├── dummy_classifier.py
│       ├── supervised_learning.py
│       └── best_catboost_params.json
│
├── main.py                     # Entry point del sistema interattivo
├── requirements.txt            # Dipendenze del progetto
└── README.md
```

---

## ⚙️ Setup dell'ambiente virtuale

### 1️⃣ Eliminare eventualmente il venv esistente

```bash
Remove-Item .venv -Recurse -Force
```

### 2️⃣ Creare un nuovo ambiente virtuale

**Powershell**
```powershell
py -3.11 -m venv .venv
```

**macOS / Linux**
```bash
python3 -m venv .venv
```

### 3️⃣ Attivare l'ambiente

```bash
.venv\Scripts\Activate.ps1
```

### 4️⃣ Aggiornare `pip`

```bash
py -m pip install --upgrade pip
```

### 5️⃣ Installare le dipendenze

```bash
pip install -r requirements.txt
```

---

## ▶️ Esecuzione del progetto

### Avviare il sistema completo

```bash
python src/main.py
```

---

## Moduli principali

| Modulo             | Descrizione                                                       | Linguaggi       |
| ------------------ | ----------------------------------------------------------------- | --------------- |
| **Supervised**     | Predizione popolarità film tramite CatBoost                       | Python          |
| **Knowledge Base** | Sistema logico con fatti e regole in Prolog interrogato da Python | Prolog + Python |
| **Ontologia**      | Struttura semantica OWL con ragionamento automatico               | OWL (Owlready2) |

---
