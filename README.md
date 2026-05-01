# AAPIN Heritage Showcase

Streamlit implementation of the AAPIN Heritage Showcase and AI for Community Idea Wall.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on a VM

```bash
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

Data is stored in `data/aapin_showcase.db`. Uploaded images are stored in `data/uploads/`.

For internal deployment, put the Streamlit app behind your normal company authentication/reverse proxy if needed.
