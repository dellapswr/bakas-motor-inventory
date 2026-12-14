const response = (res, statusCode, messageOrData, data) => {
  const body = { status: statusCode >= 400 ? 'fail' : 'success' };

  if (typeof messageOrData === 'string') {
    body.message = messageOrData;
  }

  if (typeof messageOrData !== 'string' && data === undefined) {
    body.data = messageOrData;
  } else if (data !== undefined) {
    body.data = data;
  }

  return res.status(statusCode).json(body);
};

export default response;
