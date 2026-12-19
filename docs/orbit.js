'use strict';

// One reusable WebGL context. Only the selected hull occupies a GPU vertex buffer.
const orbit = (() => {
  const canvas = document.createElement('canvas');
  canvas.tabIndex = 0;
  const angles = {'01':[46,19], '06':[56,24], '08':[48,25], '10':[53,19], '14':[33,23],
    '15':[44,24], '20':[42,14], '22':[38,16], '24':[48,17], '27':[39,22]};
  let gl, program, shadowProgram, buffer, shadowMap, target;
  let serial = 0, active = '', count = 0, frame = 0;
  let yaw, pitch, start, fit, zoom, dx, dy, meter;
  const pointers = new Map();
  const mapSize = 2048;

  async function readModel(id) {
    const tag = document.createElement('script');
    tag.src = 'models/' + id + '.js';
    await new Promise((resolve, reject) => {
      tag.onload = resolve;
      tag.onerror = () => reject(new Error('Missing mesh ' + id));
      document.head.append(tag);
    }).finally(() => tag.remove());
    const bin = atob(tag.mesh);
    tag.mesh = null;
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; ++i) bytes[i] = bin.charCodeAt(i);
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const data = await new Response(stream).arrayBuffer();
    const [nv, nf] = new Uint32Array(data, 0, 2);
    if (data.byteLength !== 8 + nv*6 + nf*16) throw new Error('Invalid mesh length');
    const points = new Int16Array(data, 8, nv*3);
    for (let i = 0; i < nv*3; i += nv)
      for (let j = i+1; j < i+nv; j++) points[j] += points[j-1];
    const indices = new Uint8Array(data, 8 + nv*6);
    const n = nf*3;
    const colors = indices.subarray(n*4);
    // Interleave packed short positions with the face paint for a single draw call.
    const result = new Uint8Array(n*10);
    const coords = new Int16Array(result.buffer);
    let v = 0;
    for (let i = 0; i < n; ++i) {
      v += indices[i] | indices[i+n]<<8 | indices[i+2*n]<<16 | indices[i+3*n]<<24;
      const j = i*5, k = i*10+6, f = Math.floor(i/3);
      coords[j] = points[v];
      coords[j+1] = points[v+nv];
      coords[j+2] = points[v+2*nv];
      result[k] = colors[f];
      result[k+1] = colors[f+nf];
      result[k+2] = colors[f+nf*2];
      result[k+3] = colors[f+nf*3] ? 255 : 0;
    }
    return {result, points, nv};
  }

  function compile(vertex, fragment) {
    const p = gl.createProgram();
    for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, '#version 300 es\nprecision highp float;\n' + source);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
      gl.attachShader(p, shader);
      gl.deleteShader(shader);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    return p;
  }

  function init() {
    gl = canvas.getContext('webgl2', {antialias:true, alpha:true});
    if (!gl) throw new Error('WebGL 2 unavailable');
    const common = `
      layout(location=0) in vec3 xyz;
      uniform mat3 sun;
      vec3 solar(vec3 p) {return (sun*p)*vec3(1.31,1.31,-1.12);}
    `;
    shadowProgram = compile(common + 'void main(){gl_Position=vec4(solar(xyz/64000.),1.);}', 'void main(){}');
    program = compile(common + `
      layout(location=1) in vec4 paint;
      uniform mat3 camera;
      uniform vec2 size, shift;
      out vec3 point, lightPos;
      out vec4 color;
      void main(){
        point = xyz/64000.;
        color = paint;
        lightPos = solar(point)*.5+.5;
        vec3 q = camera*point;
        float w = 1.-q.z*.32;
        gl_Position = vec4(q.xy*size + shift*w, -q.z*.84, w);
      }`, `
      uniform highp sampler2DShadow depthMap;
      uniform mat3 camera, sun;
      in vec3 point, lightPos;
      in vec4 color;
      out vec4 pixel;
      void main(){
        vec3 n = normalize(cross(dFdx(point),dFdy(point)));
        vec3 eye = transpose(camera)*vec3(0.,0.,3.125)-point;
        vec3 v = normalize(eye);
        vec3 l = transpose(sun)*vec3(0.,0.,1.);
        float diffuse = max(dot(n,l),0.);
        float light = texture(depthMap,lightPos-vec3(0.,0.,.00025));
        vec3 sky = mix(vec3(.13,.15,.19),vec3(.48,.54,.65),n.z*.5+.5);
        vec3 normal = camera*n;
        float fill = max(0.,dot(normal,normalize(vec3(.8,.2,.5))));
        vec3 base = pow(color.rgb,vec3(2.2));
        float fresnel = pow(1.-clamp(dot(n,v),0.,1.),3.);
        float spec = pow(max(0.,dot(n,normalize(l+v))),48.);
        vec3 lit = base*(sky + light*diffuse*vec3(1.08,1.,.89) + fill*vec3(.21,.28,.39));
        lit += vec3(.34,.4,.49)*spec*light + vec3(.11,.17,.24)*fresnel;
        lit += color.a*(base*2.4+vec3(.06));
        pixel = vec4(pow(lit,vec3(1./2.2)),1.);
      }`);
    gl.enable(gl.DEPTH_TEST);
    buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 3, gl.SHORT, false, 10, 0);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(1, 4, gl.UNSIGNED_BYTE, true, 10, 6);
    shadowMap = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, shadowMap);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, mapSize, mapSize);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    target = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, target);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, shadowMap, 0);
    gl.drawBuffers([gl.NONE]);
    gl.readBuffer(gl.NONE);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    for (const p of [program, shadowProgram]) {
      gl.useProgram(p);
      gl.uniformMatrix3fv(gl.getUniformLocation(p,'sun'), false, basis(-.32, .94));
    }
  }

  function basis(a, b) {
    const x = Math.sin(a), y = Math.cos(a), h = Math.sin(b), r = Math.cos(b);
    return [-y,-x*h,x*r, x,-y*h,y*r, 0,r,h];
  }

  function upload({result, points, nv}) {
    const m = basis(...start);
    let maxX = 0, maxY = 0;
    for (let i = 0; i < nv; ++i) {
      const x = points[i], y = points[nv+i], z = points[nv*2+i];
      const w = 64000 - .32*(x*m[2]+y*m[5]+z*m[8]);
      maxX = Math.max(maxX, Math.abs((x*m[0]+y*m[3])/w));
      maxY = Math.max(maxY, Math.abs((x*m[1]+y*m[4]+z*m[7])/w));
    }
    fit = [maxX,maxY];
    count = result.byteLength / 10;
    gl.bufferData(gl.ARRAY_BUFFER, result, gl.STATIC_DRAW);
    // The light stays in model space. Render its depth map only once per ship.
    gl.useProgram(shadowProgram);
    gl.bindFramebuffer(gl.FRAMEBUFFER, target);
    gl.viewport(0, 0, mapSize, mapSize);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.POLYGON_OFFSET_FILL);
    gl.polygonOffset(1.4, 2);
    gl.drawArrays(gl.TRIANGLES, 0, count);
    gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.useProgram(program);
  }

  function draw() {
    frame = 0;
    if (!count || !canvas.isConnected) return;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    const dpr = Math.min(devicePixelRatio, 2, 2600/Math.max(w,h));
    const width = Math.round(w*dpr), height = Math.round(h*dpr);
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
    }
    gl.viewport(0, 0, width, height);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const scale = Math.min(.88*w/fit[0], .82*h/fit[1])*zoom;
    gl.uniform2f(gl.getUniformLocation(program,'size'), scale/w, scale/h);
    gl.uniform2f(gl.getUniformLocation(program,'shift'), 2*dx/w, -2*dy/h);
    gl.uniformMatrix3fv(gl.getUniformLocation(program,'camera'), false, basis(yaw,pitch));
    gl.drawArrays(gl.TRIANGLES, 0, count);
    meter.textContent = Math.round(zoom*100) + '%';
    canvas.dataset.hull = active;
  }

  const update = () => { if (!frame) frame = requestAnimationFrame(draw); };
  new ResizeObserver(update).observe(canvas);
  function reset() {
    [yaw,pitch] = start;
    zoom = 1;
    dx = dy = 0;
    update();
  }

  function magnify(factor, x=0, y=0) {
    const next = Math.min(32, Math.max(.4,zoom*factor));
    dx = x+(dx-x)*next/zoom;
    dy = y+(dy-y)*next/zoom;
    zoom = next;
    update();
  }

  function rotate(x,y) {
    yaw += x*.009;
    pitch = Math.min(1.57,Math.max(-1.57,pitch+y*.009));
    update();
  }

  canvas.oncontextmenu = e => e.preventDefault();
  canvas.onwheel = e => {
    e.preventDefault();
    magnify(Math.exp(-Math.sign(e.deltaY)*.16), e.offsetX-canvas.clientWidth/2, e.offsetY-canvas.clientHeight/2);
  };
  canvas.onpointerdown = e => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, e);
  };
  canvas.onlostpointercapture = e => pointers.delete(e.pointerId);
  canvas.onpointermove = e => {
    const prev = pointers.get(e.pointerId);
    if (!prev) return;
    const x = e.clientX-prev.clientX, y = e.clientY-prev.clientY;
    pointers.set(e.pointerId,e);
    if (pointers.size === 2) {
      const other = [...pointers.values()].find(p => p !== e);
      const distance = p => Math.hypot(p.clientX-other.clientX,p.clientY-other.clientY);
      dx += x/2;
      dy += y/2;
      magnify(distance(e)/Math.max(distance(prev),1), (e.offsetX+other.offsetX-canvas.clientWidth)/2,
        (e.offsetY+other.offsetY-canvas.clientHeight)/2);
    } else if (e.buttons === 2 || e.buttons === 4 || e.shiftKey) {
      dx += x;
      dy += y;
      update();
    } else rotate(x,y);
  };
  canvas.onkeydown = e => {
    const keys = {ArrowLeft:()=>rotate(-12,0), ArrowRight:()=>rotate(12,0),
      ArrowUp:()=>rotate(0,12), ArrowDown:()=>rotate(0,-12), '+':()=>magnify(1.25),
      '=':()=>magnify(1.25), '-':()=>magnify(.8), '0':reset};
    if (Object.hasOwn(keys,e.key)) {
      e.preventDefault();
      e.stopPropagation();
      keys[e.key]();
    }
  };
  canvas.onwebglcontextlost = e => {
    e.preventDefault();
    active = '';
    count = 0;
    gl = null;
    if (canvas.isConnected) canvas.parentElement.querySelector('output').textContent =
      t('图形设备中断，请重新打开 3D。','Graphics interrupted. Reopen 3D.');
  };

  function leave() {
    serial++;
    pointers.clear();
    document.body.classList.remove('expanded');
  }

  async function show(viewer, ship) {
    const request = serial;
    viewer.innerHTML = `<span class="tag">B52 · 3D</span><output></output>
      <div class="orbitTools"><button>−</button><span></span><button>+</button>
      <button>${t('复位','Reset')}</button><button>${expand}</button></div>`;
    const status = viewer.querySelector('output');
    meter = viewer.querySelector('.orbitTools span');
    const buttons = viewer.querySelectorAll('button');
    const labels = [t('缩小','Zoom out'),t('放大','Zoom in'),t('复位','Reset'),t('展开或收起','Toggle full view')];
    const actions = [()=>magnify(.8),()=>magnify(1.25), reset, ()=>document.body.classList.toggle('expanded')];
    buttons.forEach((button,i) => {label(button,labels[i]);button.onclick=actions[i];});
    label(canvas, ship.id+' · '+title(ship)+t('，方向键旋转，正负键缩放，0 复位',' · Arrows rotate, +/- zoom, 0 resets'));
    try {
      if (!gl) init();
      if (ship.id !== active) {
        buttons.forEach(b => b.disabled = true);
        status.textContent = t('正在载入舰体…','Loading hull…');
        const mesh = await readModel(ship.id);
        if (serial !== request) return;
        start = angles[ship.design].map(x => x*Math.PI/180);
        upload(mesh);
        active = ship.id;
        reset();
        buttons.forEach(b => b.disabled = false);
      }
      status.textContent = '';
      viewer.prepend(canvas);
      draw();
    } catch (error) {
      if (serial !== request) return;
      console.error(error);
      viewer.querySelector('.orbitTools').remove();
      status.textContent = t('模型加载失败。请检查模型文件并使用支持 WebGL 2 的新版浏览器，可切回单舰查看渲染图。',
        'Model unavailable. Check the model files and browser support for WebGL 2. Select Single for renders.');
    }
  }
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') document.body.classList.remove('expanded');
  });
  return {show, leave};
})();
