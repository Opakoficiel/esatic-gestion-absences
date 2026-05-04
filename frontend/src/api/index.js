import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' }
})

api.interceptors.request.use(cfg => {
  const token = localStorage.getItem('access_token')
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  return cfg
})

api.interceptors.response.use(
  res => res,
  async err => {
    const orig = err.config
    if (err.response?.status === 401 && !orig._retry) {
      orig._retry = true
      const refresh = localStorage.getItem('refresh_token')
      if (refresh) {
        try {
          const r = await axios.post('/api/v1/auth/refresh', {}, {
            headers: { Authorization: `Bearer ${refresh}` }
          })
          localStorage.setItem('access_token', r.data.access_token)
          orig.headers.Authorization = `Bearer ${r.data.access_token}`
          return api(orig)
        } catch {
          localStorage.clear(); window.location.href = '/login'
        }
      } else {
        localStorage.clear(); window.location.href = '/login'
      }
    }
    return Promise.reject(err)
  }
)

export const authApi = {
  login:   d   => api.post('/auth/login', d),
  me:      ()  => api.get('/auth/me'),
  refresh: ()  => api.post('/auth/refresh'),
  changePassword: d => api.put('/auth/me', d),
}

export const adminApi = {
  dashboard:    ()      => api.get('/admin/dashboard'),
  getFilieres:  ()      => api.get('/admin/filieres'),
  createFiliere:(d)     => api.post('/admin/filieres', d),
  updateFiliere:(id,d)  => api.put(`/admin/filieres/${id}`, d),
  deleteFiliere:(id)    => api.delete(`/admin/filieres/${id}`),
  getMatieres:  ()      => api.get('/admin/matieres'),
  createMatiere:(d)     => api.post('/admin/matieres', d),
  updateMatiere:(id,d)  => api.put(`/admin/matieres/${id}`, d),
  deleteMatiere:(id)    => api.delete(`/admin/matieres/${id}`),
  getEnseignants:  ()     => api.get('/admin/enseignants'),
  createEnseignant:(d)    => api.post('/admin/enseignants', d),
  updateEnseignant:(id,d) => api.put(`/admin/enseignants/${id}`, d),
  deleteEnseignant:(id)   => api.delete(`/admin/enseignants/${id}`),
  getEtudiants:  (p)    => api.get('/admin/etudiants', { params: p }),
  createEtudiant:(d)    => api.post('/admin/etudiants', d),
  updateEtudiant:(id,d) => api.put(`/admin/etudiants/${id}`, d),
  deleteEtudiant:(id)   => api.delete(`/admin/etudiants/${id}`),
  getParents:    (eid)  => api.get(`/admin/etudiants/${eid}/parents`),
  addParent:     (eid,d)=> api.post(`/admin/etudiants/${eid}/parents`, d),
  getSeances:  (p)    => api.get('/admin/seances', { params: p }),
  createSeance:(d)    => api.post('/admin/seances', d),
  updateSeance:(id,d) => api.put(`/admin/seances/${id}`, d),
  deleteSeance:(id)   => api.delete(`/admin/seances/${id}`),
  getAbsences:  (p)   => api.get('/admin/absences', { params: p }),
  exportAbsencesCSV: (p) => api.get('/admin/absences', { params: { ...p, format: 'csv' }, responseType: 'blob' }),
  exportAbsencesPDF: (p) => api.get('/admin/absences', { params: { ...p, format: 'pdf' }, responseType: 'blob' }),
  getJustifs:   ()    => api.get('/admin/justifications'),
  traiterJustif:(id,d)=> api.put(`/admin/justifications/${id}`, d),
}

export const enseignantApi = {
  getSeances:    (p)      => api.get('/enseignant/seances', { params: p }),
  getAppel:      (sid)    => api.get(`/enseignant/seances/${sid}/appel`),
  soumettreAppel:(sid,d)  => api.post(`/enseignant/seances/${sid}/appel`, d),
  updateStatut:  (sid,eid,d) => api.put(`/enseignant/seances/${sid}/appel/${eid}`, d),
  lockAppel:     (sid)    => api.post(`/enseignant/seances/${sid}/appel/lock`),
  exportAppelCSV:(sid)    => api.get(`/enseignant/seances/${sid}/export`, { params: { format: 'csv' }, responseType: 'blob' }),
  exportAppelPDF:(sid)    => api.get(`/enseignant/seances/${sid}/export`, { params: { format: 'pdf' }, responseType: 'blob' }),
}

export const etudiantApi = {
  getAbsences: (p)     => api.get('/etudiant/absences', { params: p }),
  justifier:   (pid,fd)=> api.post(`/etudiant/absences/${pid}/justifier`, fd, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
}

export default api
