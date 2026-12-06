import express from 'express';
import routes from '../routes/index.js';
import ErrorHandler from '../middlewares/error.js';
import cors from 'cors';

const app = express();

app.use(express.json());
app.use(cors({
  origin: '*',
}));
app.use(routes);
app.use((req, res) => {
  res.status(404).json({
    status: 'fail',
    message: 'Endpoint tidak ditemukan',
    data: null,
  });
});
app.use(ErrorHandler);

export default app;