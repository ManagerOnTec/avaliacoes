# Django Project

Aplicação Django configurada para funcionar em **desenvolvimento local** e **produção em ambiente cloud/container** utilizando variáveis de ambiente.

A configuração utiliza:

- python-decouple
- dotenv
- Redis
- Google Cloud Storage
- MySQL ou SQLite

---

# Configuração de ambiente

Todas as configurações do sistema são controladas via **variáveis de ambiente** definidas no arquivo `.env`.

O `.env` **não deve ser versionado no Git**.

---

# Variáveis de ambiente

## Segurança

### SECRET_KEY

Chave principal do Django usada para criptografia.

Exemplo:
