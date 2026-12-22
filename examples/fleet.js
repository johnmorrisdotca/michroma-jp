(() => {
  "use strict";
  const find = id => document.getElementById(id);
  const view = document.querySelector("canvas");
  const gl = view.getContext("webgl", { antialias:true, alpha:true });
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const { PI, sin, cos } = Math;
  const labels = {
    ship: [["Lettering","船名"],["Tank 01","タンク"],["Ship","全体"]],
    planet: [["Jupiter","木星","もくせい"],["Mars","火星","かせい"],["Neptune","海王星","かいおうせい"]]
  };
  let scene = "ship", index = 0, weight = 700, close = false;
  let playing = !reduced.matches, time = 0, offset = 0, last = 0, frame = 0, drag;
  if (!gl) {
    find("mode").textContent = "3D needs WebGL";
    find("caption").textContent = "ISV KAMINARI · カミナリ · SPX-207";
    document.querySelectorAll("button").forEach(button => button.disabled = true);
    return;
  }

  const program = gl.createProgram();
  function shader(type, source) {
    const part = gl.createShader(type);
    gl.shaderSource(part, source);
    gl.compileShader(part);
    if (!gl.getShaderParameter(part,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(part));
    gl.attachShader(program,part);
  }
  shader(gl.VERTEX_SHADER,`
    attribute vec3 xyz, rgb, normal;
    attribute vec2 coords;
    uniform vec3 center, right, up, eye;
    uniform vec2 scale;
    varying vec2 uv;
    varying vec3 color, n;
    void main() {
      vec3 p = xyz - center;
      gl_Position = vec4(scale * vec2(dot(p,right),dot(p,up)), -dot(p,eye)/1300.,1.);
      n = vec3(dot(normal,right),dot(normal,up),dot(normal,eye));
      uv = coords;
      color = rgb;
    }`);
  shader(gl.FRAGMENT_SHADER,`
    precision mediump float;
    varying vec2 uv;
    varying vec3 color, n;
    uniform sampler2D ink;
    void main() {
      vec3 N = normalize(n);
      if (N.z < 0.) N = -N;
      vec3 light = normalize(vec3(-.37,.76,.63));
      float sun = max(dot(N,light),0.);
      vec3 albedo = color;
      if (uv.x >= 0.) albedo = texture2D(ink,uv).rgb;
      vec3 sky = vec3(.24,.33,.46) + vec3(.85,.77,.62)*sun;
      float rim = pow(1.-abs(N.z),4.);
      gl_FragColor = vec4(albedo * sky + vec3(.13,.21,.29)*rim,1.);
    }`);
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  gl.enable(gl.DEPTH_TEST);
  const uniform = name => gl.getUniformLocation(program,name);
  const camera = ["center","right","up","eye","scale"].map(uniform);
  const buffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  for (const [name,width,start] of [["xyz",3,0],["normal",3,3],["rgb",3,6],["coords",2,9]]) {
    const attr = gl.getAttribLocation(program,name);
    gl.enableVertexAttribArray(attr);
    gl.vertexAttribPointer(attr,width,gl.FLOAT,false,44,4*start);
  }
  gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);

  // Assemble the two primitives used by the original Uchusen Rockets ship.
  const sub = (a,b) => a.map((v,i)=>v-b[i]);
  const cross = ([x,y,z],[a,b,c]) => [y*c-z*b,z*a-x*c,x*b-y*a];
  const mix = (a,b,k) => a.map((v,i)=>v+k*b[i]);
  let vertices = [];
  function vertex(p,n,col) {
    vertices.push(...p.slice(0,3),...n,...col,p[3]??-1,p[4]??-1);
  }
  function tri(a,b,c,col) {
    const n = cross(sub(b,a),sub(c,a));
    const len = Math.hypot(...n);
    if (len<1e-7) return;
    const normal = n.map(v=>v/len);
    for (const p of [a,b,c]) vertex(p,normal,col);
  }
  function quad(a,b,c,d,col) {
    tri(a,b,c,col);
    tri(c,d,a,col);
  }
  function module(at,items) {
    for (const [hex,steps,origin,u,v,w,depth,outline] of items) {
      const col = [1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)/255);
      if (steps) {
        const ring = i => u.map(([r,y])=>[at[0]+origin[0]+r*sin(i*2*PI/steps),at[1]+y,at[2]+origin[1]+r*cos(i*2*PI/steps)]);
        let a = ring(0);
        for (let i=1;i<=steps;i++) {
          const b = ring(i);
          for (let j=1;j<a.length;j++) quad(a[j-1],b[j-1],b[j],a[j],col);
          a = b;
        }
      } else {
        const face = side=>outline.map(([x,y])=>mix(mix(mix(mix(at,origin,1),u,x),v,y),w,side*depth/2));
        const a = face(-1), b = face(1);
        for (let i=1;i<a.length-1;i++) {
          tri(a[0],a[i],a[i+1],col);
          tri(b[0],b[i],b[i+1],col);
        }
        for (let i=0,j=a.length-1;i<a.length;j=i++) quad(a[i],a[j],b[j],b[i],col);
      }
    }
  }

  // A curved strip at the starboard lettering station, 230 m up tank 1.
  const white = [1,1,1];
  function decal() {
    const edge = (t,x) => {
      const a = PI/4 + (t-.5)*.57;
      return [80+41.6*sin(a),570+70*(x-.5),80+41.6*cos(a),x,t];
    };
    for (let i=0;i<40;i++) quad(edge(i/40,0),edge(i/40,1),edge((i+1)/40,1),edge((i+1)/40,0),white);
  }
  function planet() {
    function point(i,j) {
      const a = i*PI/64, b = j*PI/64;
      const n = [sin(a)*sin(b),cos(b),cos(a)*sin(b)];
      return [...n,i/128,j/64];
    }
    for (let j=0;j<64;j++) for (let i=0;i<128;i++) {
      const a=point(i,j), b=point(i+1,j), c=point(i+1,j+1), d=point(i,j+1);
      for (const p of [a,b,c,c,d,a]) vertex(p,p.slice(0,3),white);
    }
  }
  let count = 0;
  function mesh() {
    if (scene==="planet") planet();
    else {
      for (const [slot,at,items] of kaminari) {
        if (index===2 || slot==="tank-1") module(at,items);
      }
      decal();
    }
    count = vertices.length/11;
    gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices),gl.STATIC_DRAW);
    vertices = [];
  }

  // The star field stays fixed behind the transparent scene.
  const stars = document.createElement("canvas");
  stars.width = stars.height = 768;
  const sky = stars.getContext("2d");
  for (let i=1;i<660;i++) {
    sky.fillStyle = "rgba(220,236,255,"+(.4+.31*sin(18*i))+")";
    sky.beginPath();
    sky.arc(384+384*sin(121*i),384+384*cos(i*17),.65+.5*sin(i*83),0,2*PI);
    sky.fill();
  }
  view.style.backgroundImage = "url("+stars.toDataURL()+"),"+getComputedStyle(view).backgroundImage;

  const paint = document.createElement("canvas");
  const g = paint.getContext("2d");
  function clouds() {
    // Illustrative banding. No maps, ephemerides or third-party textures.
    const colors = [
      ["#b18060","#edd4ab","#fff3d8","#bf7552","#774738"],
      ["#963f27","#df7142","#ffa76b","#9a4025","#702919"],
      ["#17359a","#3977ce","#71c8fa","#2858bc","#243495"]
    ][index];
    g.fillStyle = colors[1];
    g.fillRect(0,0,2048,1024);
    let seed = 7;
    function noise() {
      seed = seed*16807%2147483647;
      return seed/2147483647;
    }
    if (index===1) {
      // Layer fine dust over broad patches of contrasting terrain.
      for (let i=0;i<16000;i++) {
        const x=noise()*2048, y=noise()*1024, r=1+noise()**6*46;
        const d=sin(x*.013)+cos(y*.023)+sin(x*.024+y*.03);
        g.globalAlpha = .06+noise()*.13;
        g.fillStyle = y<77 || y>945 ? "#fff4d7" : colors[d>1?4:d<-.6?2:0];
        g.beginPath();
        g.ellipse(x,y,r*1.6,r,0,0,2*PI);
        g.fill();
      }
    } else for (let i=0;i<1800;i++) {
      const y = noise()*1024;
      const f = sin(y*.047)+.46*sin(y*.16)+noise()*.47;
      g.strokeStyle = colors[Math.min(4,Math.floor((f+1.6)*1.4))];
      g.globalAlpha = .1+.2*noise();
      g.lineWidth = 1 + noise()*6;
      g.beginPath();
      for (let j=0;j<=128;j++) {
        const x = j*PI/64;
        const dy = sin(6*x+y*.011)+sin(17*x-y*.02)*.55+.35*sin(31*x);
        g.lineTo(j*16,y+dy*(5));
      }
      g.stroke();
    }
    g.globalAlpha = 1;
    if (index===0) {
      for (let i=90;i>0;i--) {
        g.beginPath();
        g.ellipse(1240,670,i,i*.54,-.18,0,2*PI);
        g.fillStyle = i>71 ? "#ffe5bc28" : "#aa402126";
        g.fill();
      }
    }
    g.fillStyle = index===0 ? "#151e2c" : "#fff8e3";
    g.font = weight+' 98px "Microma JP"';
    g.fillText(labels.planet[index][0].toUpperCase(),1024,507,634);
    g.font = weight+' 52px "Microma JP"';
    g.fillText(labels.planet[index][2],1024,589);
  }
  function repaint() {
    paint.width = 2048;
    paint.height = 1024;
    g.textAlign = "center";
    if (scene==="planet") clouds();
    else {
      g.fillStyle = "#e4e2db";
      g.fillRect(0,0,2048,1024);
      g.scale(1,1.47);
      g.fillStyle = "#111f2b";
      g.font = weight+' 184px "Microma JP"';
      g.fillText("ISV KAMINARI",1024,276,1930);
      g.font = weight+' 129px "Microma JP"';
      g.fillText("SPX-207",588,535);
      g.fillText("カミナリ",1560,535);
      g.fillStyle = "#d65a29";
      g.fillRect(1113,412,15,140);
    }
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,paint);
    gl.generateMipmap(gl.TEXTURE_2D);
    draw();
  }
  function draw() {
    const ratio = view.width/view.height;
    const globe = scene==="planet";
    let center, x, y, z, width;
    if (globe) {
      const a = PI+.65*sin(time*.45)+offset;
      center = [0,0,0];
      x = [cos(a),0,-sin(a)];
      y = [0,1,0];
      z = [sin(a),0,cos(a)];
      width = Math.max(2.2,2.24*ratio);
    } else {
      const a = PI/4 + offset + (index===0 ? .28*sin(.55*time):time*.25);
      const b = .11+.16*sin(.35*time);
      z = [sin(a)*cos(b),sin(b),cos(a)*cos(b)];
      y = [-cos(a),0,sin(a)];
      x = cross(y,z);
      center = [[80,570,80],[80,560,80],[0,910,0]][index];
      width = [167,506,2080][index];
      if (index===2) width = Math.max(width,ratio*1040);
      if (index===0) width = Math.max(112,Math.min(width,ratio*77));
    }
    if (close) width *= .71;
    const turn = (globe ? .15:.17)+.035*sin(.41*time);
    const rotate = (a,b,t) => a.map((v,i)=>v*cos(t)+b[i]*sin(t));
    gl.uniform3fv(camera[0],center);
    gl.uniform3fv(camera[1],rotate(x,y,-turn));
    gl.uniform3fv(camera[2],rotate(y,x,turn));
    gl.uniform3fv(camera[3],z);
    gl.uniform2f(camera[4],2/width,2*ratio/width);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLES,0,count);
  }
  function start() {
    cancelAnimationFrame(frame);
    last = 0;
    find("motion").textContent = playing ? "Pause" : "Play";
    if (playing && !document.hidden && !drag) frame = requestAnimationFrame(tick);
  }
  function tick(now) {
    if (!last) last = now;
    if (now-last>=1000/30-1) {
      time += Math.min(.1,(now-last)/1000);
      last = now;
      draw();
    }
    frame = requestAnimationFrame(tick);
  }
  function reset(render=true) {
    offset = time = 0;
    close = false;
    find("zoom").textContent = "Closer";
    if (!render) return;
    draw();
  }
  function select(key,value) {
    for (const btn of document.querySelectorAll("[data-"+key+"]"))
      btn.setAttribute("aria-pressed",String(btn.dataset[key]===String(value)));
  }
  function subject(i) {
    index = i;
    select("subject",i);
    const [name,kanji,kana] = labels[scene][index];
    find("mode").textContent = scene==="ship" ? "SPX-207 / ORIGINAL DESIGN / "+name.toUpperCase() : "SPX / PAINTED LABELS";
    const text = scene==="ship" ? "ISV KAMINARI · カミナリ" : name.toUpperCase()+" · "+kana;
    find("caption").textContent = text;
    view.setAttribute("aria-label",text+" / "+name+" "+kanji);
    mesh();
    reset(false);
    repaint();
  }
  function switchScene(next) {
    scene = next;
    select("scene",scene);
    find("objects").replaceChildren(...labels[scene].map(([name,kanji],i)=>{
      const b = document.createElement("button");
      b.dataset.subject = i;
      const span = document.createElement("span");
      span.lang = "ja";
      span.textContent = kanji;
      b.append(name,span);
      b.onclick = ()=>subject(i);
      return b;
    }));
    subject(0);
  }
  for (const btn of document.querySelectorAll("[data-scene]"))
    btn.onclick = ()=>switchScene(btn.dataset.scene);
  for (const btn of document.querySelectorAll("[data-weight]"))
    btn.onclick = ()=>{
      weight = Number(btn.dataset.weight);
      select("weight",weight);
      repaint();
    };
  find("motion").onclick = ()=>{playing=!playing;start();};
  find("reset").onclick = reset;
  find("zoom").onclick = ()=>{
    close = !close;
    find("zoom").textContent = close ? "Farther" : "Closer";
    draw();
  };
  view.onkeydown = event=>{
    if (event.code==="Space") find("motion").click();
    else if (event.key==="ArrowRight" || event.key==="ArrowLeft") {
      offset += event.key==="ArrowRight" ? -.12 : .12;
      draw();
    } else return;
    event.preventDefault();
  };
  view.onpointerdown = e=>{
    view.setPointerCapture(e.pointerId);
    drag = { x:e.clientX, offset };
    start();
  };
  view.onpointermove = e=>{
    if (!drag) return;
    offset = drag.offset - 4*(e.clientX-drag.x)/view.clientWidth;
    draw();
  };
  view.onlostpointercapture = ()=>{drag=null;start();};
  document.addEventListener("visibilitychange",start);
  reduced.addEventListener("change",()=>{playing=!reduced.matches;start();});
  view.addEventListener("webglcontextlost",()=>cancelAnimationFrame(frame));
  view.addEventListener("webglcontextrestored",()=>location.reload());
  new ResizeObserver(()=>{
    const ratio = Math.min(2,devicePixelRatio,1920/view.clientWidth);
    view.width = Math.round(view.clientWidth*ratio);
    view.height = Math.round(view.clientHeight*ratio);
    gl.viewport(0,0,view.width,view.height);
    draw();
  }).observe(view);
  switchScene(scene);
  Promise.all([400,700].map(w=>document.fonts.load(w+' 90px "Microma JP"'))).then(repaint);
  start();
})();
