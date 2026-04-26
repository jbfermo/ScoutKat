const path = require('path');

module.exports = {
  mode: 'production',
  entry: path.resolve(__dirname, 'popup', 'index.jsx'), // Use absolute path
  output: {
    path: path.resolve(__dirname, 'popup'),
    filename: 'bundle.js',
  },
  module: {
    rules: [
      {
        test: /\.jsx?$/,
        exclude: /node_modules/,
        use: {
          loader: 'babel-loader',
        },
      },
      {
        test: /\.css$/i,
        use: ['style-loader', 'css-loader'],
      },
    ],
  },
  resolve: {
    extensions: ['.js', '.jsx'],
  },
};