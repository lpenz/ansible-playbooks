FROM debian:trixie

# install debian packages:
ENV DEBIAN_FRONTEND=noninteractive
# hadolint ignore=DL3008
RUN set -e -x; \
    apt-get update; \
    apt-get install -y --no-install-recommends locales \
        openssh-client \
        python3-pip python3-setuptools python3-wheel \
        flake8 \
        ansible \
        shellcheck \
        gnupg \
        git tmux \
        lsb-release \
        sudo; \
    rm -rf /var/lib/apt/lists/*

# setup su and locale
RUN set -e -x; \
    sed -i '/pam_rootok.so$/aauth sufficient pam_permit.so' /etc/pam.d/su; \
    echo 'en_US.UTF-8 UTF-8' >> /etc/locale.gen; locale-gen
ENV LC_ALL=en_US.UTF-8

CMD ["./test"]
