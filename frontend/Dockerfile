FROM node:20-alpine

WORKDIR /frontend
COPY . /frontend/

ARG VITE_API_BASE

ENV VITE_API_BASE=${VITE_API_BASE}
RUN npm install
RUN npm run build


CMD ["npm", "run", "preview", "--", "--host"]
