// Componentes compartilhados: botão copiar, quiz e mapa do stack.
document.querySelectorAll('pre:not(.saida)').forEach(pre => {
  const texto = pre.innerText, b = document.createElement('button');
  b.textContent = 'copiar';
  b.onclick = () => navigator.clipboard.writeText(texto.trim())
    .then(() => b.textContent = 'copiado', () => b.textContent = 'selecione e copie');
  pre.append(b);
});

// <div class="quiz" data-quiz='[{"p":"pergunta","o":["a","b"],"c":0,"e":"explicação"}]'></div>
document.querySelectorAll('.quiz').forEach(div => {
  JSON.parse(div.dataset.quiz).forEach((q, n) => {
    const f = document.createElement('fieldset'), l = document.createElement('legend'), r = document.createElement('p');
    l.textContent = `${n + 1}. ${q.p}`;
    r.className = 'nota'; r.setAttribute('aria-live', 'polite');
    f.append(l);
    const bs = q.o.map((t, i) => {
      const b = document.createElement('button');
      b.textContent = t;
      b.onclick = () => {
        bs.forEach(x => x.disabled = true);
        bs[q.c].classList.add('certa');
        if (i !== q.c) b.classList.add('errada');
        r.textContent = (i === q.c ? 'Certo. ' : 'Não é essa. ') + q.e;
      };
      f.append(b); return b;
    });
    f.append(r); div.append(f);
  });
});

// <mapa-stack foco="px4,gazebo"></mapa-stack>: sem foco, tudo aparece em destaque.
// Com o atributo lidar, mostra também o caminho do sensor até o ROS 2 (lição 11).
customElements.define('mapa-stack', class extends HTMLElement {
  connectedCallback() {
    const foco = (this.getAttribute('foco') || '').split(',').filter(Boolean);
    const op = (...ids) => !foco.length || ids.every(i => foco.includes(i)) ? 1 : .22;
    const caixa = (id, x, y, w, h, t, s) => `<g opacity="${op(id)}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="6" fill="#f2efe6" stroke="#22252a" stroke-width="${id === 'px4' ? 2.5 : 1.2}"/>
      <text x="${x + w / 2}" y="${y + 30}" text-anchor="middle" font-weight="600" font-size="17">${t}</text>
      ${s.map((l, i) => `<text x="${x + w / 2}" y="${y + 51 + i * 17}" text-anchor="middle" font-size="13" fill="#555">${l}</text>`).join('')}</g>`;
    const fio = (a, b, x1, y1, x2, y2, tx, ty, t, anc = 'middle') => `<g opacity="${op(a, b)}"><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#a8431f" stroke-width="2" marker-end="url(#s)" marker-start="url(#s)"/>
      ${t.map((l, i) => `<text x="${tx}" y="${ty + i * 16}" text-anchor="${anc}" font-size="13" fill="#a8431f">${l}</text>`).join('')}</g>`;
    this.innerHTML = `<div class="rolagem"><svg viewBox="0 0 720 390" role="img" aria-label="QGroundControl fala MAVLink com o PX4. Nós ROS 2 falam DDS com o Agent, que fala XRCE-DDS com o PX4. O Gazebo troca sensores e motores com o PX4." font-family="Charter,Georgia,serif">
      <defs><marker id="s" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 8 4 0 8z" fill="#a8431f"/></marker></defs>
      ${caixa('qgc', 10, 20, 210, 82, 'QGroundControl', ['planeja e supervisiona', 'a missão'])}
      ${caixa('ros2', 500, 10, 210, 66, 'Nós ROS 2', ['seus algoritmos'])}
      ${caixa('agent', 500, 146, 210, 66, 'XRCE-DDS Agent', ['tradutor'])}
      ${caixa('px4', 225, 150, 200, 100, 'PX4', ['estima, controla', 'e executa a missão'])}
      ${caixa('gazebo', 225, 312, 200, 66, 'Gazebo', ['o mundo físico, simulado'])}
      ${fio('qgc', 'px4', 130, 104, 224, 190, 20, 160, ['MAVLink', 'UDP 14550'], 'start')}
      ${fio('ros2', 'agent', 605, 78, 605, 144, 617, 116, ['DDS'], 'start')}
      ${fio('agent', 'px4', 498, 185, 427, 195, 463, 228, ['XRCE-DDS', 'UDP 8888'])}
      ${fio('px4', 'gazebo', 325, 252, 325, 310, 340, 278, ['sensores sobem,', 'motores descem'], 'start')}
      ${this.hasAttribute('lidar') ? `<path d="M427 345H462V43H498" fill="none" stroke="#a8431f" stroke-width="2" marker-end="url(#s)"/><text x="472" y="300" font-size="13" fill="#a8431f">lidar, pelo ros_gz_bridge</text>` : ''}
    </svg></div>`;
  }
});
