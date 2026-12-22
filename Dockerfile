FROM debian:bookworm-slim@sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e
COPY packages.txt /tmp/packages.txt
RUN apt-get update && xargs apt-get install -y --no-install-recommends </tmp/packages.txt && apt-get clean && rm -rf /var/lib/apt/lists/* && install -d -o 12001 -g 12001 -m 0700 /data
COPY verify.sh release.pem SHA256SUMS.sig SHA256SUMS panopt-linux-x64-0.3.30.tar.gz /tmp/
RUN cd /tmp && sh verify.sh && tar xzf panopt-linux-x64-0.3.30.tar.gz -C /opt && rm panopt-linux-x64-0.3.30.tar.gz
USER 12001:12001
ENV PANOPT_CONTAINER=1 HOME=/data
ENTRYPOINT ["/opt/panopt/panopt"]
