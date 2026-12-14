FROM debian:testing

# install debian packages:
ENV DEBIAN_FRONTEND=noninteractive
# hadolint ignore=DL3008
RUN set -e -x; \
    apt-get update; \
    apt-get install -y --no-install-recommends locales \
        ansible python3-apt gpg openssh-server lsb-release git sudo; \
    rm -rf /var/lib/apt/lists/*

# setup su and locale
RUN set -e -x; \
    echo 'en_US.UTF-8 UTF-8' >> /etc/locale.gen; locale-gen; \
    sed -i '/pam_rootok.so$/aauth sufficient pam_permit.so' /etc/pam.d/su
ENV LC_ALL=en_US.UTF-8

COPY entrypoint /

CMD ["/entrypoint"]
