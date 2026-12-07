# LokSetu AI — Boli-to-Bazaar Heritage Marketplace

LokSetu AI is a Vidarbha heritage craft marketplace and AI assistant platform connecting rural artisans directly with buyers across **Nagpur, Bhandara, and Wardha** — featuring Vision AI craft detection, a transparent Fair-Price Engine, 6-language voice & Smart AI Sahayak support, and SHA-256 Anti-Fake QR Passports with Prepaid-UPI-only checkout.

## Supported Vidarbha Crafts

- **Bhandara Karvati Kathi Sarees** (GI Application #390, Mohadi & Pauni)
- **Nagpur Handloom** (Umred & Kamptee Cluster)
- **Wardha Bamboo Crafts** (Wardha & Seloo Tribal Cluster)
- **Maharashtra Warli Paintings** (GI Application #239)
- **Nagpur Orange Products** (GI Application #385, Kalmeshwar & Katol)

## Repository Structure

```text
LokSetu_AI_Module/
├── app.py                      # Main Flask web & API server
├── requirements.txt            # Python dependencies
├── loksetu/                    # Core backend modules
│   ├── __init__.py
│   ├── aditi_ai_engine.py      # Vision / Voice / QR ML pipeline
│   ├── multilingual.py         # 6-language fluent AI Sahayak & TTS cleaner
│   ├── pricing_engine.py       # Fair-Price & artisan payout recommendation engine
│   └── qr_generator.py         # Pure-Python QR PNG generator
├── data/                       # Craft cost benchmarks & live catalog JSON
│   ├── craft_cost_lookup.csv
│   └── products_live.json
├── models/                     # Trained Keras model & class labels
│   ├── keras_model.h5
│   └── labels.txt
├── assets/                     # Sample capture image
│   └── live_captured_product.jpg
├── static/                     # Frontend JS, CSS, logo, and craft photos
├── templates/                  # Jinja2 HTML template (index.html)
├── qr_codes/                   # Generated SHA-256 QR passport PNGs
├── uploads/                    # Uploaded / webcam capture storage
└── tests/                      # Automated API test suite
    └── test_app.py
```

## Quick Start

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

   *(Core web server runs with `Flask` and `requests`; TensorFlow/OpenCV/SpeechRecognition are optional and fall back cleanly when omitted.)*

2. **Run the server**

   ```bash
   python app.py
   ```

   Open `http://127.0.0.1:5050` in your browser.

3. **Run tests**

   ```bash
   pytest
   ```

## Key Features & API Endpoints

- `GET /` — Buyer Marketplace, AI Upload & Detection Studio, and Artisan Portal (OTP + Gaon Sahayak mode)
- `GET /api/health` — Server, model, pricing engine, and language status
- `GET /api/products` — Live marketplace listings (`scope=live`) or artisan dashboard (`scope=artisan`)
- `POST /api/detect-craft` — Vision craft detection + Fair-Price breakdown
- `POST /api/ai-sahayak` — 6-language (`en`, `hi`, `mr`, `gu`, `bn`, `ta`) Smart AI Sahayak responses & product explanations
- `POST /api/tts` — Neural speech audio (`audio/mpeg`) for all 6 languages
- `POST /api/speech-to-text` — Backend WAV speech transcription fallback
- `POST /api/publish-product` — Publish live with SHA-256 QR Passport or save as private draft
- `POST /api/verify-qr` — Cryptographic QR passport verification
- `POST /api/checkout` — Prepaid-UPI-only checkout (blocks Cash on Delivery)
