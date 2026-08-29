import { Request, Response, NextFunction } from 'express';

/**
 * バリデーション用の型定義
 */
export interface ValidationError {
  field: string;
  message: string;
}

/**
 * リクエストボディのバリデーション結果
 */
export interface ValidationResult {
  isValid: boolean;
  errors: ValidationError[];
}

/**
 * デバイス制御コマンドのバリデーション
 * POST /api/devices/:id/control の body をチェック
 */
export const validateControlCommand = (body: any): ValidationResult => {
  const errors: ValidationError[] = [];

  // command フィールドは必須
  if (!body.command) {
    errors.push({
      field: 'command',
      message: 'command is required'
    });
  } else if (typeof body.command !== 'string') {
    errors.push({
      field: 'command',
      message: 'command must be a string'
    });
  } else if (body.command.length === 0) {
    errors.push({
      field: 'command',
      message: 'command cannot be empty'
    });
  }

  // value フィールドは optional だが、存在する場合は型チェック
  if (body.value !== undefined && body.value !== null) {
    if (typeof body.value !== 'string' && typeof body.value !== 'number') {
      errors.push({
        field: 'value',
        message: 'value must be a string or number'
      });
    }
  }

  // delay フィールドは optional で、数値なら範囲チェック
  if (body.delay !== undefined && body.delay !== null) {
    if (typeof body.delay !== 'number') {
      errors.push({
        field: 'delay',
        message: 'delay must be a number'
      });
    } else if (body.delay < 0 || body.delay > 300000) {
      // 0-300秒（ミリ秒単位）
      errors.push({
        field: 'delay',
        message: 'delay must be between 0 and 300000 milliseconds'
      });
    }
  }

  return {
    isValid: errors.length === 0,
    errors
  };
};

/**
 * デバイス ID のバリデーション
 * パラメータの :id が有効か確認
 */
export const validateDeviceId = (id: string): ValidationResult => {
  const errors: ValidationError[] = [];

  if (!id) {
    errors.push({
      field: 'id',
      message: 'device id is required'
    });
  } else if (typeof id !== 'string') {
    errors.push({
      field: 'id',
      message: 'device id must be a string'
    });
  } else if (id.length === 0) {
    errors.push({
      field: 'id',
      message: 'device id cannot be empty'
    });
  }

  return {
    isValid: errors.length === 0,
    errors
  };
};

/**
 * Express ミドルウェア: リクエストボディの JSON パース確認
 * body-parser エラーをハンドル
 */
export const jsonErrorHandler = (
  err: any,
  _req: Request,
  res: Response,
  next: NextFunction
): any => {
  if (err instanceof SyntaxError && 'body' in err) {
    return res.status(400).json({
      success: false,
      error: 'Bad Request',
      message: 'Invalid JSON in request body',
      timestamp: new Date().toISOString()
    });
  }
  return next(err);
};