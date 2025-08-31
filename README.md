## Features

### Phase 3: AI-Powered Q&A ✅
- **Real-time Question Answering**: Ask anything about Rajasthan's history, culture, and attractions
- **Voice Input Support**: Speak your questions using the mobile app
- **Multilingual Support**: Works with English, Hindi, and other Indian languages
- **Context-Aware Responses**: AI understands the context of Rajasthan tourism
- **Natural Language Processing**: Powered by fine-tuned DistilBERT model

### Key Components
- **AI Training**: Custom model trained on Rajasthan tourism data
- **Backend Integration**: FastAPI endpoints for AI queries
- **Mobile App**: Voice input and text-to-speech capabilities
- **Fallback System**: Robust error handling and backup responses

## API Endpoints

### AI Services
- `POST /api/v1/ai/query` - Get AI-powered answers
- `GET /api/v1/ai/health` - Check AI service status
- `GET /api/v1/ai/test` - Test AI functionality

## Development Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### AI Models
```bash
cd ai-models
pip install -r requirements.txt
cd training
python train_nlp_model.py
```

### Mobile App
```bash
cd frontend/mobile
npm install
npx pod-install  # for iOS
npm start
```

## Phase 6: Social Feed & Leaderboard ✅ COMPLETED

### Features Implemented:
- **Social Feed**: Users can create posts with text and images
- **Like System**: Users can like/unlike posts
- **Comments**: Users can comment on posts
- **Leaderboard**: Global ranking system based on points
- **Badges**: Achievement system with categories
- **Gamification**: Points awarded for social activities

### API Endpoints:
```
POST    /social/posts              # Create post
GET     /social/posts              # Get all posts
POST    /social/posts/{id}/like    # Like a post
DELETE  /social/posts/{id}/like    # Unlike a post
POST    /social/posts/{id}/comment # Add comment
GET     /social/leaderboard        # Get leaderboard
POST    /social/badges             # Create badge
GET     /social/badges             # Get all badges
```

### Mobile Screens:
- Social Feed Screen
- Create Post Form
- Leaderboard Screen
- Badges Collection Screen

### Database Tables:
- `posts` - User posts with images
- `comments` - Post comments
- `likes` - Post likes with uniqueness constraint
- `badges` - Achievement badges
- `user_badges` - User badge awards
- `leaderboard` - User rankings and points

### Deployment:
```bash
# Run Phase 6 deployment
./scripts/deploy_phase6.sh
```

### Testing:
```bash
# Run social feature tests
cd backend
pytest tests/test_social.py -v
```
