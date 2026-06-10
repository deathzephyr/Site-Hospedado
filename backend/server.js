const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const bcrypt = require('bcrypt');
const path = require('path');
const nodemailer = require('nodemailer');
const fs = require('fs');

// Importação correta para evitar erros de ObjectId
const { Schema, Types: { ObjectId } } = mongoose;

const app = express();

// ==================== CONFIGURAÇÕES ====================
app.use(cors());
app.use(express.json({ limit: '50mb' }));
app.use(express.static(path.join(__dirname, 'public')));

// ==================== CONEXÃO COM O BANCO ====================
const mongoURI = 'mongodb://localhost:27017/hyperzone';

// Adicionado try/catch para não quebrar o VS Code se o Mongo não estiver ligado
mongoose.connect(mongoURI)
  .then(() => console.log('🟢 Conectado ao MongoDB!'))
  .catch(err => {
    console.error('🔴 Erro ao conectar ao MongoDB:', err);
    console.log('⚠️ Verifique se o MongoDB está rodando em localhost:27017');
  });

// ==================== MODELOS ====================
const UserSchema = new Schema({
  username: { type: String, required: true, unique: true },
  name: { type: String, required: true },
  email: { type: String, required: true, unique: true },
  password: { type: String, required: true },
  avatar: String,
  bio: String,
  phone: String,
  isPrivate: { type: Boolean, default: false },
  language: { type: String, default: 'pt-BR' },
  blockedUsers: [{ type: ObjectId, ref: 'User' }],
  following: [{ type: ObjectId, ref: 'User' }],
  followers: [{ type: ObjectId, ref: 'User' }],
  savedPosts: [{ type: ObjectId, ref: 'Post' }],
  hiddenPosts: [{ type: ObjectId, ref: 'Post' }],
  resetCode: String,
  resetCodeExpires: Date,
  readTimestamps: { type: Map, of: Date, default: {} },
  globalBackground: String,
  chatBackgrounds: { type: Map, of: String, default: {} },
  myGames: [{ type: Object }]
});

const PostSchema = new Schema({
  userId: { type: ObjectId, ref: 'User' },
  content: String,
  media: { type: String },
  mediaType: { type: String },
  // CORREÇÃO APLICADA: Mudei para Object para aceitar qualquer estrutura (name, image, logo, etc)
  game: { type: Object }, 
  likes: { type: Number, default: 0 },
  likedBy: [String],
  reposts: { type: Number, default: 0 },
  repostedBy: [String],
  saves: { type: Number, default: 0 },
  savedBy: [String],
  reports: { type: Number, default: 0 },
  comments: [{
    userId: { type: ObjectId, ref: 'User' },
    text: String,
    date: { type: Date, default: Date.now },
    likes: { type: Number, default: 0 },
    likedBy: [String],
    replies: [{
      userId: { type: ObjectId, ref: 'User' },
      text: String,
      date: { type: Date, default: Date.now }
    }]
  }],
  timestamp: { type: Date, default: Date.now }
});

const MessageSchema = new Schema({
  from: String,
  to: String,
  text: String,
  media: String,
  mediaType: String,
  // CORREÇÃO APLICADA: Mudei para Object aqui também para consistência
  game: { type: Object },
  date: { type: Date, default: Date.now }
});

const User = mongoose.model('User', UserSchema);
const Post = mongoose.model('Post', PostSchema);
const Message = mongoose.model('Message', MessageSchema);

const transporter = nodemailer.createTransport({
  service: 'gmail',
  auth: {
    user: 'seu_email@gmail.com',
    pass: 'sua_senha_de_app'
  }
});

// ==================== ROTAS DE AUTENTICAÇÃO ====================
app.post('/api/auth/register', async (req, res) => {
  try {
    const { username, name, email, password, phone } = req.body;
    if (await User.findOne({ email })) return res.status(400).json({ error: 'Este email já está cadastrado.' });
    if (await User.findOne({ username })) return res.status(400).json({ error: 'Este nome de usuário já existe.' });
    
    const hashedPassword = await bcrypt.hash(password, 10);
    const newUser = new User({ username, name, email, password: hashedPassword, phone });
    await newUser.save();
    
    // IMPORTANTE: Converter ID para String para salvar no localStorage
    const userData = { id: newUser._id.toString(), username: newUser.username, name: newUser.name, avatar: newUser.avatar, bio: newUser.bio, language: newUser.language };
    res.status(201).json(userData);
  } catch (error) {
    res.status(500).json({ error: 'Erro no servidor.' });
  }
});

app.post('/api/auth/login', async (req, res) => {
  try {
    const { email, password } = req.body;
    const identifier = email;
    const user = await User.findOne({
      $or: [
        { email: identifier },
        { username: identifier },
        { phone: identifier }
      ]
    });
    if (!user) return res.status(401).json({ error: 'Usuário não encontrado.' });
    
    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch) return res.status(401).json({ error: 'Senha incorreta.' });

    // IMPORTANTE: Converter ID para String para evitar erros de URL
    const userData = { 
      id: user._id.toString(), 
      username: user.username, 
      name: user.name, 
      avatar: user.avatar, 
      bio: user.bio,
      globalBackground: user.globalBackground,
      chatBackgrounds: user.chatBackgrounds ? Object.fromEntries(user.chatBackgrounds) : {},
      language: user.language || 'pt-BR'
    };
    res.json(userData);
  } catch (error) {
    res.status(500).json({ error: 'Erro no servidor.' });
  }
});

app.post('/api/forgot-password', async (req, res) => {
  const { email } = req.body;
  try {
    const user = await User.findOne({ email });
    if (!user) return res.status(404).json({ error: 'Usuário não encontrado.' });
    const code = Math.floor(100000 + Math.random() * 900000).toString();
    user.resetCode = code;
    user.resetCodeExpires = Date.now() + 600000;
    await user.save();
    console.log(`Código de recuperação para ${email}: ${code}`);
    res.json({ message: 'Código enviado.' });
  } catch (error) {
    res.status(500).json({ error: 'Erro ao enviar email.' });
  }
});

app.post('/api/reset-password', async (req, res) => {
  const { email, code, newPassword } = req.body;
  try {
    const user = await User.findOne({ email, resetCode: code, resetCodeExpires: { $gt: Date.now() } });
    if (!user) return res.status(400).json({ error: 'Código inválido.' });
    user.password = await bcrypt.hash(newPassword, 10);
    user.resetCode = undefined;
    user.resetCodeExpires = undefined;
    await user.save();
    res.json({ message: 'Senha alterada!' });
  } catch (error) {
    res.status(500).json({ error: 'Erro ao redefinir senha.' });
  }
});

// ==================== ROTAS DE USUÁRIO ====================
app.put('/api/user/:id', async (req, res) => {
  try {
    const { name, username, bio, avatar, myGames } = req.body;
    
    const existingUser = await User.findOne({ username, _id: { $ne: req.params.id } });
    if (existingUser) return res.status(400).json({ error: 'Nome de usuário já em uso.' });
    
    const updatedUser = await User.findByIdAndUpdate(req.params.id, { name, username, bio, avatar, myGames }, { new: true });
    
    const userData = { id: updatedUser._id.toString(), username: updatedUser.username, name: updatedUser.name, avatar: updatedUser.avatar, bio: updatedUser.bio, myGames: updatedUser.myGames };
    res.json(userData);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao atualizar' });
  }
});

app.get('/api/user/:id', async (req, res) => {
  try {
    const userId = req.params.id;
    
    if (!mongoose.Types.ObjectId.isValid(userId)) {
        return res.status(400).json({ error: 'ID de usuário inválido' });
    }

    const user = await User.findById(userId).select('-password').lean();
    
    if (!user) return res.status(404).json({ error: 'Usuário não encontrado' });
    
    user.id = user._id.toString();
    
    res.json(user);
  } catch (error) {
    console.error('Erro ao buscar usuário:', error);
    res.status(500).json({ error: 'Erro ao buscar usuário' });
  }
});

app.put('/api/user/follow/:id', async (req, res) => {
  try {
    const { id } = req.params;
    const { userId } = req.body;

    if (!mongoose.Types.ObjectId.isValid(id) || !mongoose.Types.ObjectId.isValid(userId)) {
        return res.status(400).json({ error: "IDs inválidos." });
    }

    const targetIdObj = new mongoose.Types.ObjectId(id);
    const userIdObj = new mongoose.Types.ObjectId(userId);

    const currentUser = await User.findById(userIdObj);
    const targetUser = await User.findById(targetIdObj);

    if (!currentUser || !targetUser) {
      return res.status(404).json({ error: "Usuário não encontrado" });
    }

    const isFollowing = currentUser.following.includes(targetIdObj);

    if (isFollowing) {
      currentUser.following = currentUser.following.filter(id => !id.equals(targetIdObj));
      targetUser.followers = targetUser.followers.filter(id => !id.equals(userIdObj));
    } else {
      currentUser.following.push(targetIdObj);
      targetUser.followers.push(userIdObj);
    }

    await currentUser.save();
    await targetUser.save();

    res.status(200).json({ message: isFollowing ? 'Deixou de seguir' : 'Seguindo com sucesso' });

  } catch (error) {
    console.error('Erro ao processar ação de seguir:', error);
    res.status(500).json({ error: 'Erro ao processar ação de seguir' });
  }
});

app.post('/api/user/mygames', async (req, res) => {
  try {
    const { userId, game } = req.body;
    if (!game) return res.status(400).json({ error: 'Jogo inválido' });
    const user = await User.findById(userId);
    
    if (user.myGames && user.myGames.some(g => g.id === game.id)) {
        return res.status(400).json({ error: 'Jogo já adicionado' });
    }
    
    await User.findByIdAndUpdate(userId, { $push: { myGames: game } });
    res.json({ success: true });
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: 'Erro ao salvar jogo' });
  }
});

app.post('/api/user/background', async (req, res) => {
  try {
    const { userId, type, targetId, image } = req.body;
    const user = await User.findById(userId);
    if (!user) return res.status(404).json({ error: 'Usuário não encontrado' });
    if (type === 'global') {
      user.globalBackground = image;
    } else if (type === 'chat' && targetId) {
      if (!user.chatBackgrounds) user.chatBackgrounds = new Map();
      user.chatBackgrounds.set(targetId, image);
    }
    await user.save();
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: 'Erro ao salvar fundo' });
  }
});

app.post('/api/user/privacy', async (req, res) => {
  try {
    const { userId } = req.body;
    const user = await User.findById(userId);
    if (!user) return res.status(404).json({ error: 'Usuário não encontrado' });
    user.isPrivate = !user.isPrivate;
    await user.save();
    res.json({ isPrivate: user.isPrivate });
  } catch (error) {
    res.status(500).json({ error: 'Erro ao alterar privacidade' });
  }
});

app.post('/api/user/block/:targetId', async (req, res) => {
  try {
    const { userId, action } = req.body;
    const targetId = req.params.targetId;
    const user = await User.findById(userId);
    if (!user) return res.status(404).json({ error: 'Usuário não encontrado' });
    if (action === 'block') {
      if (!user.blockedUsers.includes(targetId)) user.blockedUsers.push(targetId);
    } else {
      user.blockedUsers = user.blockedUsers.filter(id => id.toString() !== targetId);
    }
    await user.save();
    res.json({ blockedUsers: user.blockedUsers });
  } catch (error) {
    res.status(500).json({ error: 'Erro ao bloquear' });
  }
});

app.post('/api/user/save/:postId', async (req, res) => {
  try {
    const { userId } = req.body;
    const postId = req.params.postId;
    const post = await Post.findById(postId);
    if(!post) return res.status(404).json({ error: 'Post não encontrado' });
    const alreadySaved = post.savedBy && post.savedBy.includes(userId);
    let updatedPost;
    if (alreadySaved) {
      updatedPost = await Post.findByIdAndUpdate(postId, { $pull: { savedBy: userId }, $inc: { saves: -1 } }, { new: true });
      await User.findByIdAndUpdate(userId, { $pull: { savedPosts: postId } });
      res.json({ saved: false, saves: updatedPost.saves || 0 });
    } else {
      updatedPost = await Post.findByIdAndUpdate(postId, { $addToSet: { savedBy: userId }, $inc: { saves: 1 } }, { new: true });
      await User.findByIdAndUpdate(userId, { $addToSet: { savedPosts: postId } });
      res.json({ saved: true, saves: updatedPost.saves || 0 });
    }
  } catch (error) {
    res.status(500).json({ error: 'Erro ao salvar' });
  }
});

app.get('/api/user/saved/:userId', async (req, res) => {
  try {
    const user = await User.findById(req.params.userId).populate({ path: 'savedPosts', populate: { path: 'userId', select: 'name username avatar' } });
    if (!user) return res.status(404).json({ error: 'Usuário não encontrado' });
    res.json(user.savedPosts.reverse());
  } catch (error) {
    res.status(500).json({ error: 'Erro ao buscar salvos' });
  }
});

app.get('/api/user/blocked/:userId', async (req, res) => {
  try {
    const user = await User.findById(req.params.userId).populate('blockedUsers', 'name username avatar');
    if (!user) return res.status(404).json({ error: 'Usuário não encontrado' });
    res.json(user.blockedUsers);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao buscar bloqueados' });
  }
});

app.post('/api/user/language', async (req, res) => {
  try {
    const { userId, lang } = req.body;
    await User.findByIdAndUpdate(userId, { language: lang });
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: 'Erro' });
  }
});

// ==================== ROTAS DE POSTS ====================
app.post('/api/posts', async (req, res) => {
  try {
    const { userId, content, media, mediaType, game } = req.body;
    // Se o userId vier como string, convertemos para ObjectId para o banco
    const userIdObj = typeof userId === 'string' ? new mongoose.Types.ObjectId(userId) : userId;
    
    const newPost = new Post({ userId: userIdObj, content, media, mediaType, game });
    await newPost.save();
    res.status(201).json(newPost);
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: 'Erro ao criar post' });
  }
});

app.get('/api/posts', async (req, res) => {
  try {
    const posts = await Post.find().sort({ timestamp: -1 })
      .populate('userId', 'name username avatar')
      .populate('comments.userId', 'name username avatar')
      .populate('comments.replies.userId', 'name username avatar');
    res.json(posts);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao buscar posts' });
  }
});

app.delete('/api/posts/:id', async (req, res) => {
  try {
    const { userId } = req.body;
    const post = await Post.findById(req.params.id);
    if (!post) return res.status(404).json({ error: 'Post não encontrado' });
    if (post.userId.toString() !== userId) return res.status(403).json({ error: 'Ação não permitida' });
    await Post.findByIdAndDelete(req.params.id);
    res.json({ message: 'Apagado' });
  } catch (error) {
    res.status(500).json({ error: 'Erro ao apagar' });
  }
});

app.post('/api/posts/hide/:id', async (req, res) => {
  try {
    const { userId } = req.body;
    await User.findByIdAndUpdate(userId, { $addToSet: { hiddenPosts: req.params.id } });
    res.json({ message: 'Post ocultado com sucesso' });
  } catch (error) {
    res.status(500).json({ error: 'Erro ao ocultar' });
  }
});

app.post('/api/posts/report/:id', async (req, res) => {
  try {
    const { userId } = req.body;
    await Post.findByIdAndUpdate(req.params.id, { $inc: { reports: 1 } });
    res.json({ message: 'Post denunciado.' });
  } catch (error) {
    res.status(500).json({ error: 'Erro ao denunciar' });
  }
});

app.post('/api/posts/like/:id', async (req, res) => {
  try {
    const { userId } = req.body;
    const post = await Post.findById(req.params.id);
    if (!post) return res.status(404).json({ error: 'Post não encontrado' });
    if (!post.likedBy.includes(userId)) {
      post.likedBy.push(userId);
      post.likes++;
    } else {
      post.likedBy = post.likedBy.filter(id => id !== userId);
      post.likes--;
    }
    await post.save();
    res.json(post);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao curtir' });
  }
});

app.post('/api/posts/comment/:id', async (req, res) => {
  try {
    const { userId, text } = req.body;
    const post = await Post.findById(req.params.id);
    if (!post) return res.status(404).json({ error: 'Post não encontrado' });
    post.comments.push({ userId, text });
    await post.save();
    const updatedPost = await Post.findById(req.params.id)
      .populate('comments.userId', 'name username avatar')
      .populate('comments.replies.userId', 'name username avatar');
    res.json(updatedPost);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao comentar' });
  }
});

app.delete('/api/posts/comment/:postId/:commentId', async (req, res) => {
  try {
    const { userId } = req.body;
    const { postId, commentId } = req.params;
    const post = await Post.findById(postId);
    if (!post) return res.status(404).json({ error: 'Post não encontrado' });
    const comment = post.comments.id(commentId);
    if (!comment) return res.status(404).json({ error: 'Comentário não encontrado' });
    if (comment.userId.toString() !== userId) return res.status(403).json({ error: 'Ação não permitida' });
    post.comments.pull(commentId);
    await post.save();
    const updatedPost = await Post.findById(postId)
      .populate('comments.userId', 'name username avatar')
      .populate('comments.replies.userId', 'name username avatar');
    res.json(updatedPost);
  } catch (error) { 
    res.status(500).json({ error: 'Erro ao excluir comentário' }); 
  }
});

app.post('/api/posts/comment/like/:postId/:commentId', async (req, res) => {
  try {
    const { userId } = req.body;
    const { postId, commentId } = req.params;
    const post = await Post.findById(postId);
    const comment = post.comments.id(commentId);
    if (!comment) return res.status(404).json({ error: 'Comentário não encontrado' });
    const index = comment.likedBy.indexOf(userId);
    if (index === -1) {
      comment.likedBy.push(userId);
      comment.likes = (comment.likes || 0) + 1;
    } else {
      comment.likedBy.splice(index, 1);
      comment.likes = Math.max(0, (comment.likes || 0) - 1);
    }
    await post.save();
    const updatedPost = await Post.findById(postId)
      .populate('comments.userId', 'name username avatar')
      .populate('comments.replies.userId', 'name username avatar');
    res.json(updatedPost);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao curtir comentário' });
  }
});

app.post('/api/posts/comment/reply/:postId/:commentId', async (req, res) => {
  try {
    const { userId, text } = req.body;
    const { postId, commentId } = req.params;
    const post = await Post.findById(postId);
    const comment = post.comments.id(commentId);
    if (!comment) return res.status(404).json({ error: 'Comentário não encontrado' });
    if (!comment.replies) comment.replies = [];
    comment.replies.push({ userId, text });
    await post.save();
    const updatedPost = await Post.findById(postId)
      .populate('comments.userId', 'name username avatar')
      .populate('comments.replies.userId', 'name username avatar');
    res.json(updatedPost);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao responder' });
  }
});

app.post('/api/posts/repost/:id', async (req, res) => {
  try {
    const { userId } = req.body;
    const postId = req.params.id;
    const post = await Post.findById(postId);
    if (!post) return res.status(404).json({ error: 'Post não encontrado' });
    if (!post.repostedBy) post.repostedBy = [];
    const index = post.repostedBy.indexOf(userId);
    if (index === -1) {
        post.repostedBy.push(userId);
        post.reposts = (post.reposts || 0) + 1;
    } else {
        post.repostedBy.splice(index, 1);
        post.reposts = Math.max(0, (post.reposts || 0) - 1);
    }
    await post.save();
    res.json(post);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao republicar' });
  }
});

app.get('/api/posts/user/:userId', async (req, res) => {
  try {
    const posts = await Post.find({ userId: req.params.userId }).sort({ timestamp: -1 }).populate('userId', 'name username avatar');
    res.json(posts);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao buscar posts' });
  }
});

// ==================== ROTAS DE BUSCA ====================
app.get('/api/search', async (req, res) => {
  try {
    const { q } = req.query;
    if (!q) return res.json([]);
    const users = await User.find({
      $or: [
        { name: { $regex: q, $options: 'i' } },
        { username: { $regex: q, $options: 'i' } }
      ]
    }).select('name username avatar bio');
    res.json(users);
  } catch (error) {
    res.status(500).json({ error: 'Erro na busca' });
  }
});

// ==================== ROTAS DE JOGOS ====================
const GAMES_FILE = path.join(__dirname, 'public', 'jogos.html');

const GAMES_TAG_REGEX = /(<script id="games-db" type="application\/json">)([\s\S]*?)(<\/script>)/;

function getGamesFromHtml() {
    try {
        const html = fs.readFileSync(GAMES_FILE, 'utf8');
        const match = html.match(GAMES_TAG_REGEX);
        if (match) {
            return JSON.parse(match[2]);
        }
        console.error('⚠️ Tag #games-db não encontrada em jogos.html');
        return [];
    } catch (err) {
        if (err.code === 'ENOENT') {
            console.error('⚠️ Arquivo public/jogos.html não encontrado');
        } else {
            console.error('⚠️ Erro ao ler jogos.html:', err.message);
        }
        return [];
    }
}

function saveGamesToHtml(games) {
    try {
        const html = fs.readFileSync(GAMES_FILE, 'utf8');
        const newJsonBlock = JSON.stringify(games, null, 4);
        const newHtml = html.replace(GAMES_TAG_REGEX, `$1\n    ${newJsonBlock}\n    $3`);

        if (newHtml === html) {
            console.error('⚠️ Não foi possível encontrar a tag para substituir');
            return false;
        }

        fs.writeFileSync(GAMES_FILE, newHtml, 'utf8');
        return true;
    } catch (err) {
        console.error('⚠️ Erro ao salvar jogos.html:', err.message);
        return false;
    }
}

// GET /api/games
app.get('/api/games', (req, res) => {
    const games = getGamesFromHtml();
    res.json(games);
});

// POST /api/games
app.post('/api/games', (req, res) => {
    const { name, genre, year } = req.body;
    if (!name) return res.status(400).json({ error: 'Nome do jogo é obrigatório' });

    const games = getGamesFromHtml();
    const newId = games.length > 0 ? Math.max(...games.map(g => g.id)) + 1 : 1;
    const newGame = { id: newId, name, genre: genre || 'Geral', year: year || new Date().getFullYear() };
    games.push(newGame);

    if (!saveGamesToHtml(games)) {
        return res.status(500).json({ error: 'Erro ao salvar no catálogo' });
    }

    res.json(newGame);
});

// PUT /api/games/:id
app.put('/api/games/:id', (req, res) => {
    const gameId = parseInt(req.params.id);
    const { name, genre, year } = req.body;

    const games = getGamesFromHtml();
    const index = games.findIndex(g => g.id === gameId);
    if (index === -1) return res.status(404).json({ error: 'Jogo não encontrado' });

    if (name !== undefined) games[index].name = name;
    if (genre !== undefined) games[index].genre = genre;
    if (year !== undefined) games[index].year = year;

    if (!saveGamesToHtml(games)) {
        return res.status(500).json({ error: 'Erro ao salvar no catálogo' });
    }

    res.json(games[index]);
});

// DELETE /api/games/:id
app.delete('/api/games/:id', (req, res) => {
    const gameId = parseInt(req.params.id);

    const games = getGamesFromHtml();
    const index = games.findIndex(g => g.id === gameId);
    if (index === -1) return res.status(404).json({ error: 'Jogo não encontrado' });

    const removed = games.splice(index, 1)[0];

    if (!saveGamesToHtml(games)) {
        return res.status(500).json({ error: 'Erro ao salvar no catálogo' });
    }

    res.json({ message: 'Jogo removido', game: removed });
});

// ==================== ROTAS DE MENSAGENS ====================
app.post('/api/messages', async (req, res) => {
  try {
    const { from, to, text, media, mediaType, game } = req.body;
    if (!text && !media && !game) return res.status(400).json({ error: 'Mensagem vazia' });
    
    const newMessage = new Message({ from, to, text, media, mediaType, game });
    await newMessage.save();
    res.status(201).json(newMessage);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao enviar mensagem' });
  }
});

app.get('/api/conversations/:userId', async (req, res) => {
  const { userId } = req.params;
  try {
    const user = await User.findById(userId);
    const readTimestamps = user.readTimestamps || new Map();
    const messages = await Message.find({ $or: [{ from: userId }, { to: userId }] }).sort({ date: -1 });
    const conversations = {};
    messages.forEach(msg => {
      const otherId = msg.from.toString() === userId ? msg.to.toString() : msg.from.toString();
      if (!conversations[otherId]) {
        let previewText = msg.text;
        if (msg.media) {
          if (msg.mediaType === 'image') previewText = '📷 Foto';
          else if (msg.mediaType === 'video') previewText = '🎥 Vídeo';
          else if (msg.mediaType === 'audio') previewText = '🎵 Áudio';
          else previewText = '📎 Arquivo';
        } else if (msg.game) {
            // CORREÇÃO AQUI TAMBÉM: use name em vez de title para consistência
            previewText = `🎮 ${msg.game.name || msg.game.title}`;
        }
        conversations[otherId] = { _id: otherId, lastMessage: previewText, timestamp: msg.date, unreadCount: 0 };
      }
      if (msg.from.toString() === otherId) {
        const lastRead = readTimestamps.get(otherId) || new Date(0);
        if (new Date(msg.date) > new Date(lastRead)) {
            if (conversations[otherId]) { conversations[otherId].unreadCount++; }
        }
      }
    });
    const userIds = Object.keys(conversations);
    const users = await User.find({ _id: { $in: userIds } }).select('name username avatar');
    const result = users.map(user => ({
      _id: user._id, name: user.name, username: user.username, avatar: user.avatar,
      lastMessage: conversations[user._id].lastMessage,
      timestamp: conversations[user._id].timestamp,
      unread: conversations[user._id].unreadCount
    }));
    res.json(result);
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Erro ao buscar conversas' });
  }
});

app.post('/api/messages/seen', async (req, res) => {
  try {
    const { userId, targetId } = req.body;
    await User.findByIdAndUpdate(userId, { $set: { [`readTimestamps.${targetId}`]: new Date() } });
    res.json({ success: true });
  } catch (err) {
    res.status(500).json({ error: 'Erro' });
  }
});

app.get('/api/messages/:user1/:user2', async (req, res) => {
  try {
    const { user1, user2 } = req.params;
    const messages = await Message.find({ $or: [{ from: user1, to: user2 }, { from: user2, to: user1 }] }).sort({ date: 1 });
    res.json(messages);
  } catch (error) {
    res.status(500).json({ error: 'Erro ao buscar mensagens' });
  }
});

app.delete('/api/messages/:user1/:user2', async (req, res) => {
  try {
    const { user1, user2 } = req.params;
    await Message.deleteMany({ $or: [{ from: user1, to: user2 }, { from: user2, to: user1 }] });
    res.json({ message: 'Conversa apagada com sucesso' });
  } catch (error) {
    res.status(500).json({ error: 'Erro ao apagar mensagens' });
  }
});

// ==================== INICIAR SERVIDOR ====================
app.get('/', (req, res) => { res.sendFile(path.join(__dirname, 'public', 'index.html')); });
const PORT = 3000;
app.listen(PORT, () => { console.log(`🚀 Servidor rodando em http://localhost:${PORT}`); });