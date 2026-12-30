const ImageKit = require("imagekit");

const hasImageKitConfig =
  process.env.IMAGEKIT_PUBLIC_KEY &&
  process.env.IMAGEKIT_PRIVATE_KEY &&
  process.env.IMAGEKIT_URL_ENDPOINT &&
  !process.env.IMAGEKIT_PUBLIC_KEY.includes("YOUR_") &&
  !process.env.IMAGEKIT_PRIVATE_KEY.includes("YOUR_") &&
  !process.env.IMAGEKIT_URL_ENDPOINT.includes("YOUR_");

const imagekit = hasImageKitConfig
  ? new ImageKit({
      publicKey: process.env.IMAGEKIT_PUBLIC_KEY,
      privateKey: process.env.IMAGEKIT_PRIVATE_KEY,
      urlEndpoint: process.env.IMAGEKIT_URL_ENDPOINT,
    })
  : null;

const uploadImage = async (fileBuffer, fileName) => {
  if (!imagekit) {
    const safeFileName = (fileName || "uploaded-image").replace(/\s+/g, "-");
    return {
      url: `https://via.placeholder.com/800x600?text=${encodeURIComponent(safeFileName)}`,
    };
  }

  return imagekit.upload({
    file: fileBuffer,
    fileName: fileName,
  });
};

module.exports = { uploadImage };