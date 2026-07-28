#!/bin/bash
set -e

REGISTRY="docker.io"
NAMESPACE="cafevisao"
VERSION=$(date +%Y%m%d)-$(git rev-parse --short HEAD)

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  CaféVisão — Publicando imagens"
echo "  Registry:  $REGISTRY"
echo "  Namespace: $NAMESPACE"
echo "  Version:   $VERSION"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Login
docker login

# Build + Tag + Push Backend
echo ""
echo "→ Backend..."
docker build -t $NAMESPACE/backend:$VERSION -t $NAMESPACE/backend:latest ./backend
docker push $NAMESPACE/backend:$VERSION
docker push $NAMESPACE/backend:latest
echo "✓ Backend publicado"

# Build + Tag + Push Frontend
echo ""
echo "→ Frontend..."
docker build -t $NAMESPACE/frontend:$VERSION -t $NAMESPACE/frontend:latest ./frontend
docker push $NAMESPACE/frontend:$VERSION
docker push $NAMESPACE/frontend:latest
echo "✓ Frontend publicado"

# Build + Tag + Push ML Worker
echo ""
echo "→ ML Worker..."
docker build -t $NAMESPACE/ml-worker:$VERSION -t $NAMESPACE/ml-worker:latest ./ml-worker
docker push $NAMESPACE/ml-worker:$VERSION
docker push $NAMESPACE/ml-worker:latest
echo "✓ ML Worker publicado"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Publicado com sucesso!"
echo ""
echo "  Imagens:"
echo "    $NAMESPACE/backend:$VERSION"
echo "    $NAMESPACE/frontend:$VERSION"
echo "    $NAMESPACE/ml-worker:$VERSION"
echo ""
echo "  Para o time usar:"
echo "    docker pull $NAMESPACE/backend:latest"
echo "    docker pull $NAMESPACE/frontend:latest"
echo "    docker pull $NAMESPACE/ml-worker:latest"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
