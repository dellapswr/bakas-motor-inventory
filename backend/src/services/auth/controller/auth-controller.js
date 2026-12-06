import { randomUUID } from 'node:crypto';
import UserRepositories from '../../users/repositories/user-repositories.js';
import RefreshTokenRepositories from '../repositories/refresh-token-repositories.js';
import TokenManager from '../../../security/token-manager.js';
import response from '../../../utils/response.js';
import AuthenticationError from '../../../exceptions/authentication-error.js';

const createRefreshToken = (userId, familyId) => {
  const refreshToken = TokenManager.generateRefreshToken({ id: userId, sid: familyId });

  return {
    refreshToken,
    refreshExpiresAt: TokenManager.getExpirationDate(refreshToken),
    familyId,
  };
};

const createTokenPair = (user) => {
  const familyId = randomUUID();
  return {
    token: TokenManager.generateAccessToken({
      id: user.id,
      role: user.role,
    }),
    ...createRefreshToken(user.id, familyId),
  };
};

export const login = async (req, res, next) => {
  try {
    const { username, password } = req.validated;
    const user = await UserRepositories.verifyUserCredential(username, password);
    if (!user) {
      throw new AuthenticationError('Username atau password tidak valid');
    }

    const tokenPair = createTokenPair(user);
    await RefreshTokenRepositories.store({
      userId: user.id,
      token: tokenPair.refreshToken,
      expiresAt: tokenPair.refreshExpiresAt,
      familyId: tokenPair.familyId,
    });

    return response(res, 200, 'Autentikasi berhasil', {
      token: tokenPair.token,
      refresh_token: tokenPair.refreshToken,
      user: {
        id: user.id,
        name: user.name,
        username: user.username,
        role: user.role,
      },
    });
  } catch (error) {
    return next(error);
  }
};

export const refresh = async (req, res, next) => {
  try {
    const { refresh_token: refreshToken } = req.validated;
    const payload = TokenManager.verifyRefreshToken(refreshToken);
    if (!Number.isInteger(payload.id)) {
      throw new AuthenticationError('Refresh token tidak valid');
    }

    const user = await UserRepositories.getUserById(payload.id);
    if (!user) {
      throw new AuthenticationError('Refresh token tidak valid');
    }

    const replacementToken = createRefreshToken(payload.id, payload.sid);
    const rotatedUser = await RefreshTokenRepositories.rotate({
      token: refreshToken,
      userId: payload.id,
      familyId: payload.sid,
      replacementToken: replacementToken.refreshToken,
      replacementExpiresAt: replacementToken.refreshExpiresAt,
    });
    if (!rotatedUser) {
      throw new AuthenticationError('Refresh token tidak valid atau sudah digunakan');
    }

    const accessToken = TokenManager.generateAccessToken({
      id: rotatedUser.id,
      role: rotatedUser.role,
    });
    return response(res, 200, 'Token berhasil diperbarui', {
      token: accessToken,
      refresh_token: replacementToken.refreshToken,
      user: {
        id: rotatedUser.id,
        username: rotatedUser.username,
        role: rotatedUser.role,
      },
    });
  } catch (error) {
    return next(error);
  }
};

export const logout = async (req, res, next) => {
  try {
    await RefreshTokenRepositories.revoke(req.validated.refresh_token);
    return response(res, 200, 'Logout berhasil', null);
  } catch (error) {
    return next(error);
  }
};
