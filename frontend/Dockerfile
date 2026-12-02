# Используем легковесный образ Node.js
FROM node:20-alpine

WORKDIR /app

# Копируем package.json и устанавливаем зависимости строго по package-lock.json
COPY package*.json ./
RUN npm ci --include=dev

# Копируем конфиги и исходный код без лишних файлов
COPY index.html .
COPY vite.config.js .
COPY tailwind.config.js .
COPY postcss.config.js .
COPY public ./public
COPY src ./src

# Открываем порт 3000 (указан в docker-compose.yml)
EXPOSE 3000

# Запускаем Vite с пробросом порта и хоста
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "3000"]