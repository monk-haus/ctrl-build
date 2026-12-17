const vertex = `
attribute vec2 position;
varying vec2 vUv;
void main() {
  vUv = position * 0.5 + 0.5;
  gl_Position = vec4(position, 0.0, 1.0);
}`;

const fragment = `
precision highp float;
uniform sampler2D map;
uniform vec2 resolution;
uniform vec2 scale;
uniform vec2 offset;
uniform float progress;
uniform float cover;
uniform sampler2D mask;
uniform float pitch;
uniform float invert;
uniform vec3 ink;
uniform vec3 paper;
varying vec2 vUv;

float hash(float n) {
  return fract(sin(n * 91.3458) * 47453.5453);
}

void main() {
  vec2 pixel = vUv * resolution;
  float column = floor(pixel.x / pitch);
  float block = max(2.0, floor(pitch * 0.5));
  vec2 cell = vec2((column + 0.5) * pitch, (floor(pixel.y / block) + 0.5) * block) / resolution;
  vec3 sampled = texture2D(map, cell * scale + offset).rgb;
  float light = dot(sampled, vec3(0.299, 0.587, 0.114));
  float tone = mix(1.0 - light, light, invert);
  float weight = clamp(tone * 1.3 - 0.1, 0.0, 1.0);
  float distance = abs(fract(pixel.x / pitch) - 0.5) * 2.0;
  float soft = 1.2 / pitch;
  float line = 1.0 - smoothstep(weight - soft, weight + soft, distance);
  vec3 engraved = mix(paper, ink, line);
  float delay = hash(column) * 0.45;
  float rise = clamp(progress * 1.45 - delay, 0.0, 1.0);
  float touch = texture2D(mask, vUv).r - hash(column + 7.0) * 0.14;
  float photo = max(step(vUv.y, rise * 1.001) * step(0.0001, rise), step(0.46, touch));
  float lift = clamp(cover * 1.3 - delay * 0.6, 0.0, 1.0);
  float shown = max(max(step(vUv.y, lift * 1.001) * step(0.0001, lift), step(0.05, touch)), photo);
  vec3 picture = texture2D(map, vUv * scale + offset).rgb;
  gl_FragColor = vec4(mix(engraved, picture, photo), shown);
}`;

export type Palette = { ink: string; paper: string; invert?: boolean };

export type View = {
  ready: Promise<void>;
  draw: (progress: number, cover?: number) => void;
  paint: (mask: HTMLCanvasElement) => void;
  resize: () => void;
  destroy: () => void;
};

function rgb(hex: string) {
  const value = parseInt(hex.replace("#", ""), 16);
  return [((value >> 16) & 255) / 255, ((value >> 8) & 255) / 255, (value & 255) / 255];
}

function compile(gl: WebGLRenderingContext, type: number, source: string) {
  const shader = gl.createShader(type);
  if (!shader) throw new Error("shader");
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  return shader;
}

function anchor(image: HTMLImageElement) {
  const parts = getComputedStyle(image).objectPosition.split(" ");
  const read = (part: string | undefined) => (part?.endsWith("%") ? parseFloat(part) / 100 : 0.5);
  return [read(parts[0]), read(parts[1])];
}

export function engrave(canvas: HTMLCanvasElement, source: HTMLImageElement, palette: Palette): View | null {
  const gl = canvas.getContext("webgl", { antialias: false, premultipliedAlpha: false, preserveDrawingBuffer: false });
  if (!gl) return null;

  const program = gl.createProgram();
  gl.attachShader(program, compile(gl, gl.VERTEX_SHADER, vertex));
  gl.attachShader(program, compile(gl, gl.FRAGMENT_SHADER, fragment));
  gl.linkProgram(program);
  gl.useProgram(program);

  const buffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const position = gl.getAttribLocation(program, "position");
  gl.enableVertexAttribArray(position);
  gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);

  const uniform = (name: string) => gl.getUniformLocation(program, name);
  gl.uniform3fv(uniform("ink"), rgb(palette.ink));
  gl.uniform3fv(uniform("paper"), rgb(palette.paper));
  gl.uniform1f(uniform("invert"), palette.invert ? 1 : 0);

  const texture = gl.createTexture();
  const touch = gl.createTexture();
  gl.activeTexture(gl.TEXTURE1);
  gl.bindTexture(gl.TEXTURE_2D, touch);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255]));
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  gl.uniform1i(uniform("mask"), 1);
  gl.uniform1i(uniform("map"), 0);
  gl.activeTexture(gl.TEXTURE0);
  let aspect = 16 / 9;
  let loaded = false;
  let last = 0;
  let level = 1;

  const fit = () => {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.max(1, Math.round(canvas.clientWidth * ratio));
    const height = Math.max(1, Math.round(canvas.clientHeight * ratio));
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
    }
    gl.viewport(0, 0, width, height);
    gl.uniform2f(uniform("resolution"), width, height);
    gl.uniform1f(uniform("pitch"), Math.max(4, Math.round(6.5 * ratio)));
    const frame = width / height;
    const [across, down] = anchor(source);
    if (frame > aspect) {
      gl.uniform2f(uniform("scale"), 1, aspect / frame);
      gl.uniform2f(uniform("offset"), 0, (1 - aspect / frame) * (1 - down));
    } else {
      gl.uniform2f(uniform("scale"), frame / aspect, 1);
      gl.uniform2f(uniform("offset"), (1 - frame / aspect) * across, 0);
    }
  };

  const draw = (progress: number, cover = level) => {
    last = progress;
    level = cover;
    if (!loaded) return;
    gl.uniform1f(uniform("progress"), progress);
    gl.uniform1f(uniform("cover"), cover);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  };

  const paint = (mask: HTMLCanvasElement) => {
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, touch);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, mask);
    gl.activeTexture(gl.TEXTURE0);
    draw(last, level);
  };

  let gone = false;
  const upload = () => {
    if (gone) return;
    aspect = source.naturalWidth / source.naturalHeight;
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, source);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    loaded = true;
    fit();
    draw(last);
  };

  const ready = source
    .decode()
    .catch(() => undefined)
    .then(() => {
      if (source.naturalWidth) upload();
    });

  return {
    ready,
    draw,
    paint,
    resize: () => {
      fit();
      draw(last);
    },
    destroy: () => {
      gone = true;
      gl.deleteTexture(texture);
      gl.deleteTexture(touch);
      gl.deleteBuffer(buffer);
      gl.deleteProgram(program);
      gl.getExtension("WEBGL_lose_context")?.loseContext();
    },
  };
}

const drivers = new WeakMap<Element, (progress: number) => void>();

export function attach(element: Element, driver: (progress: number) => void) {
  drivers.set(element, driver);
}

export function reveal(element: Element | null | undefined, progress: number) {
  if (element) drivers.get(element)?.(progress);
}
