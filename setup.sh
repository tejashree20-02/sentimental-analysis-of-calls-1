#!/bin/bash
# Setup and Launch Script for Real-time Sentiment Analysis Platform

echo "╔════════════════════════════════════════════════════════╗"
echo "║   🎤 Real-time Sentiment Analysis Platform v1.0        ║"
echo "║                                                        ║"
echo "║   Setup & Launch Guide                                 ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if running on Windows or Linux
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    IS_WINDOWS=true
else
    IS_WINDOWS=false
fi

# Function to print colored output
print_step() {
    echo -e "${BLUE}→${NC} $1"
}

print_success() {
    echo -e "${GREEN}✅${NC} $1"
}

print_error() {
    echo -e "${RED}❌${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠️ ${NC} $1"
}

# ============================================
# STEP 1: Install Frontend Dependencies
# ============================================
echo ""
print_step "Installing Frontend Dependencies..."
cd frontend
if npm install; then
    print_success "Frontend dependencies installed"
else
    print_error "Failed to install frontend dependencies"
    exit 1
fi
cd ..

# ============================================
# STEP 2: Create Python Virtual Environment
# ============================================
echo ""
print_step "Setting up Python Virtual Environment..."

if [[ "$IS_WINDOWS" == true ]]; then
    if python -m venv venv; then
        print_success "Virtual environment created"
        source venv/Scripts/activate
    else
        print_error "Failed to create virtual environment"
        exit 1
    fi
else
    if python3 -m venv venv; then
        print_success "Virtual environment created"
        source venv/bin/activate
    else
        print_error "Failed to create virtual environment"
        exit 1
    fi
fi

# ============================================
# STEP 3: Install Backend Dependencies
# ============================================
echo ""
print_step "Installing Backend Dependencies..."
if pip install -r requirements.txt; then
    print_success "Backend dependencies installed"
else
    print_error "Failed to install backend dependencies"
    exit 1
fi

# ============================================
# STEP 4: Initialize ML Model
# ============================================
echo ""
print_step "Initializing ML Model..."
cd "ML service(scikit-learn)"
if python model.py; then
    print_success "ML model trained and saved"
else
    print_warning "ML model training may have issues, will run in demo mode"
fi
cd ..

# ============================================
# STEP 5: Create .env files
# ============================================
echo ""
print_step "Creating configuration files..."

# Frontend .env
if [[ ! -f "frontend/.env" ]]; then
    cat > frontend/.env << EOF
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
EOF
    print_success "Created frontend/.env"
else
    print_warning "frontend/.env already exists"
fi

# Backend .env (optional - for Azure/OpenAI keys)
if [[ ! -f ".env" ]]; then
    cat > .env << EOF
# Azure Configuration
AZURE_STORAGE_CONNECTION_STRING=your-connection-string-here
AZURE_CONTAINER_NAME=audio-files

# OpenAI Configuration
OPENAI_API_KEY=sk-your-api-key-here
EOF
    print_warning "Created .env - Please add your Azure/OpenAI credentials"
else
    print_warning ".env already exists"
fi

# ============================================
# STEP 6: Launch Services
# ============================================
echo ""
echo "╔════════════════════════════════════════════════════════╗"
echo "║                    All Setup Complete!                 ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""
print_success "Ready to launch services"
echo ""

# Provide launch instructions
if [[ "$IS_WINDOWS" == true ]]; then
    echo -e "${YELLOW}🔧 To launch the application:${NC}"
    echo ""
    echo -e "${BLUE}Terminal 1 - Backend API:${NC}"
    echo "  cd 'BACKEND (FastAPI)'"
    echo "  ..\venv\Scripts\activate"
    echo "  python main.py"
    echo "  📍 API will be available at: http://localhost:8000"
    echo ""
    echo -e "${BLUE}Terminal 2 - Frontend UI:${NC}"
    echo "  cd frontend"
    echo "  npm run dev"
    echo "  🌐 App will be available at: http://localhost:5173"
    echo ""
else
    echo -e "${YELLOW}🔧 To launch the application:${NC}"
    echo ""
    echo -e "${BLUE}Terminal 1 - Backend API:${NC}"
    echo "  cd 'BACKEND (FastAPI)'"
    echo "  source ../../venv/bin/activate"
    echo "  python main.py"
    echo "  📍 API will be available at: http://localhost:8000"
    echo ""
    echo -e "${BLUE}Terminal 2 - Frontend UI:${NC}"
    echo "  cd frontend"
    echo "  npm run dev"
    echo "  🌐 App will be available at: http://localhost:5173"
    echo ""
fi

echo -e "${GREEN}✨ Setup complete! Happy analyzing! ✨${NC}"
