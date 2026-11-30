FROM debian:bookworm-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends openssh-server postgresql-client && \
    rm -rf /var/lib/apt/lists/* && \
    useradd -m -s /bin/bash administrador && \
    random_password="$(head -c 32 /dev/urandom | base64)" && \
    printf 'administrador:%s\n' "$random_password" | chpasswd && \
    unset random_password && \
    mkdir -p /run/sshd /home/administrador/.ssh

COPY sshd_config /etc/ssh/sshd_config
COPY keys/authorized_keys /home/administrador/.ssh/authorized_keys

RUN chown -R administrador:administrador /home/administrador/.ssh && \
    chmod 700 /home/administrador/.ssh && \
    chmod 600 /home/administrador/.ssh/authorized_keys

EXPOSE 22

CMD ["/usr/sbin/sshd", "-D", "-e"]

