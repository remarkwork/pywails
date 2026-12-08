(() => {
  const mimeTypes = {
    png: "image/png",
    jpg: "image/jpeg",
    jpeg: "image/jpeg",
    gif: "image/gif",
    webp: "image/webp",
    svg: "image/svg+xml",
    bmp: "image/bmp",
    ico: "image/x-icon",
  };

  const bound = () => {
    const api = window.go && window.go.storage && window.go.storage.Store;
    if (!api) {
      throw new Error("pywails storage is only available inside the exported app");
    }
    return api;
  };

  const call = async (method, ...args) => bound()[method](...args);

  const encode = (blob) =>
    new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result.split(",")[1]);
      reader.onerror = () => reject(reader.error);
      reader.readAsDataURL(blob);
    });

  const decode = (text) => Uint8Array.from(atob(text), (char) => char.charCodeAt(0));

  const toBlob = async (source) => {
    if (typeof source === "string") {
      return (await fetch(source)).blob();
    }
    return source instanceof Blob ? source : new Blob([source]);
  };

  const writeBlob = async (name, blob) => call("WriteBase64", name, await encode(blob));

  const extension = (name) => name.split(".").pop().toLowerCase();

  const storage = {
    path: () => call("Path"),
    exists: (name) => call("Exists", name),
    list: (directory = "") => call("List", directory),
    remove: (name) => call("Delete", name),
    readText: (name) => call("ReadText", name),
    writeText: (name, text) => call("WriteText", name, text),
    readJSON: async (name) => JSON.parse(await call("ReadText", name)),
    writeJSON: (name, value) => call("WriteText", name, JSON.stringify(value, null, 2)),
    readBytes: async (name) => decode(await call("ReadBase64", name)),
    writeBytes: (name, data) => writeBlob(name, new Blob([data])),
    readImage: async (name) => {
      const type = mimeTypes[extension(name)] || "application/octet-stream";
      return URL.createObjectURL(new Blob([await storage.readBytes(name)], { type }));
    },
    writeImage: async (name, source) => writeBlob(name, await toBlob(source)),
  };

  window.pywails = { storage };
})();
