import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
})

export const projectsAPI = {
  getList: (params, signal) => api.get('/projects/', { params, signal }),
  getFeatured: (signal) => api.get('/projects/featured/', { signal }),
  getDetail: (slug, signal) => api.get(`/projects/${encodeURIComponent(slug)}/`, { signal }),
  getCategories: (signal) => api.get('/projects/categories/', { signal }),
}

export function itemsFrom(data) {
  return Array.isArray(data) ? data : data?.results ?? []
}
