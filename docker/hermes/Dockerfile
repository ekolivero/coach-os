FROM nousresearch/hermes-agent:latest

USER root

COPY docker/hermes/patch_api_server_reasoning.py /tmp/patch_api_server_reasoning.py

RUN python3 /tmp/patch_api_server_reasoning.py \
    && rm /tmp/patch_api_server_reasoning.py \
    && mkdir -p /workspace \
    && chown -R hermes:hermes /workspace

USER hermes
