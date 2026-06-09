FROM ghcr.io/open-webui/open-webui:main

COPY docker/open-webui/coachos-questionnaire.js /app/build/static/coachos-questionnaire.js
COPY docker/open-webui/patch_index.py /tmp/patch_index.py

RUN python /tmp/patch_index.py && rm /tmp/patch_index.py

