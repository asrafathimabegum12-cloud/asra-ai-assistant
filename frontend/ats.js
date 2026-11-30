const atsForm = document.getElementById('atsForm');
const atsResult = document.getElementById('atsResult');

if (atsForm) {
  atsForm.addEventListener('submit', async (event) => {
    event.preventDefault();

    const formData = new FormData();
    const file = document.getElementById('atsResumeInput').files[0];
    const jobDescription = document.getElementById('atsJobDescription').value.trim();
    if (!jobDescription) {
      atsResult.classList.remove('hidden');
      atsResult.innerHTML = '<div class="empty-state">Please paste the job description first.</div>';
      return;
    }

    formData.append('job_description', jobDescription);
    formData.append('user_id', getCurrentUserId());
    if (file) {
      formData.append('file', file);
    }

    atsResult.classList.remove('hidden');
    atsResult.innerHTML = '<div class="empty-state">Analyzing resume...</div>';

    try {
      const response = await fetch(`${window.API_BASE}/api/ats/check`, {
        method: 'POST',
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'ATS check failed.');

      const atsScore = Math.max(0, Math.min(100, Number(data.estimated_score) || 0));
      const matchedSkills = data.matched_skills || [];
      const missingSkills = data.missing_skills || [];
      const allSkillsCount = matchedSkills.length + missingSkills.length;
      const matchedPercent = allSkillsCount ? Math.round((matchedSkills.length / allSkillsCount) * 100) : 0;
      const missingPercent = allSkillsCount ? 100 - matchedPercent : 0;

      // Destroy the previous charts if the user checks another resume.
      if (window.atsScoreChart) window.atsScoreChart.destroy();
      if (window.atsSkillsChart) window.atsSkillsChart.destroy();

      atsResult.innerHTML = `
        <section class="ats-visual-summary">
          <article class="ats-chart-card">
            <h3>Estimated ATS match</h3>
            <div class="ats-doughnut-wrap">
              <canvas id="atsScoreChart" aria-label="Estimated ATS match percentage"></canvas>
              <div class="ats-doughnut-label">
                <strong>${atsScore}%</strong>
                <span>match</span>
              </div>
            </div>
            <p class="ats-chart-caption">Estimated match based on resume and job-description keywords.</p>
          </article>
          <article class="ats-chart-card">
            <h3>Skill keyword coverage</h3>
            <div class="ats-skill-percent-row">
              <span>Matched</span><strong>${matchedPercent}%</strong>
            </div>
            <div class="ats-percent-track"><span style="width:${matchedPercent}%"></span></div>
            <div class="ats-skill-percent-row">
              <span>Missing</span><strong>${missingPercent}%</strong>
            </div>
            <div class="ats-percent-track missing"><span style="width:${missingPercent}%"></span></div>
            <p class="ats-chart-caption">${matchedSkills.length} matched and ${missingSkills.length} missing skill keyword${allSkillsCount === 1 ? '' : 's'}${allSkillsCount ? ' detected in the job description' : ' detected'}.</p>
            <canvas id="atsSkillsChart" aria-label="Matched and missing skills chart"></canvas>
          </article>
        </section>
        <div class="info-block">
          <strong>Matched skills:</strong> ${matchedSkills.join(', ') || 'None found'}
        </div>
        <div class="info-block">
          <strong>Missing skills:</strong> ${missingSkills.join(', ') || 'No major gaps detected'}
        </div>
        <div class="info-block">
          <strong>Resume sections detected:</strong> ${(data.resume_sections || []).join(', ') || 'None detected'}
        </div>
        <div class="info-block">
          <strong>Improvement suggestions:</strong>
          <ul class="bullet-list">
            ${(data.improvement_suggestions || []).map((item) => `<li>${item}</li>`).join('') || '<li>No extra suggestions.</li>'}
          </ul>
        </div>
        <p class="match-note">${data.estimated_match_note || ''}</p>
      `;

      const scoreCanvas = document.getElementById('atsScoreChart');
      const skillsCanvas = document.getElementById('atsSkillsChart');

      if (scoreCanvas && skillsCanvas) {
        const drawDonut = (canvas, score) => {
          const w=260,h=220,d=window.devicePixelRatio||1;canvas.width=w*d;canvas.height=h*d;
          const c=canvas.getContext('2d');c.scale(d,d);const x=w/2,y=92,r=62;
          c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.strokeStyle='rgba(148,163,184,.22)';c.lineWidth=20;c.stroke();
          c.beginPath();c.arc(x,y,r,-Math.PI/2,-Math.PI/2+Math.PI*2*Math.max(0,Math.min(score,100))/100);c.strokeStyle='#8b70ff';c.lineWidth=20;c.lineCap='round';c.stroke();
          c.fillStyle='#f4f5ff';c.font='bold 28px Segoe UI';c.textAlign='center';c.fillText(`${Math.round(score)}%`,x,y+9);
          c.fillStyle='#aab2d2';c.font='12px Segoe UI';c.fillText('Estimated match',x,190);
        };
        const drawBars = (canvas, matched, missing) => {
          const w=300,h=220,d=window.devicePixelRatio||1;canvas.width=w*d;canvas.height=h*d;
          const c=canvas.getContext('2d');c.scale(d,d);const max=Math.max(matched,missing,1),items=[['Matched',matched,'#8b70ff'],['Missing',missing,'#59658f']];
          items.forEach((item,i)=>{const y=54+i*72;c.fillStyle='#b9c0dc';c.font='12px Segoe UI';c.fillText(item[0],12,y-8);c.fillStyle='rgba(148,163,184,.16)';c.fillRect(12,y,w-30,22);c.fillStyle=item[2];c.fillRect(12,y,(w-30)*item[1]/max,22);c.fillStyle='#f4f5ff';c.fillText(String(item[1]),w-16,y-8);});
        };
        drawDonut(scoreCanvas, atsScore);
        drawBars(skillsCanvas, matchedSkills.length, missingSkills.length);
      }
    } catch (error) {
      atsResult.innerHTML = `<div class="empty-state">${error.message || 'Unable to check ATS score.'}</div>`;
    }
  });
}

