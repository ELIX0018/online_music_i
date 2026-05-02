import { defineStore } from 'pinia'
import { ref, computed, watch } from 'vue'
import api from '../api'

export const usePlayerStore = defineStore('player', () => {
  const currentSong = ref(null)
  const playlist = ref([])
  const currentIndex = ref(-1)
  const isPlaying = ref(false)
  const playMode = ref('list')
  const loopMode = ref('all')
  const currentTime = ref(0)
  const duration = ref(0)
  const volume = ref(0.8)
  const isRecording = ref(false)
  
  const lyrics = ref([])
  const rawLyrics = ref('')
  const currentLyricIndex = ref(-1)
  const isLyricsVisible = ref(true)
  const lyricsLoading = ref(false)

  const hasNext = computed(() => {
    if (playlist.value.length === 0) return false
    if (loopMode.value === 'single') return true
    if (currentIndex.value < playlist.value.length - 1) return true
    if (loopMode.value === 'all') return true
    return false
  })

  const hasPrev = computed(() => {
    if (playlist.value.length === 0) return false
    if (loopMode.value === 'single') return true
    if (currentIndex.value > 0) return true
    if (loopMode.value === 'all') return true
    return false
  })

  async function recordPlay(song) {
    if (!song || isRecording.value) return
    
    isRecording.value = true
    try {
      await api.post('/play', {
        id: song.id,
        song: song.song,
        alias: song.alias,
        sing: song.sing,
        pic: song.pic,
        url: song.url
      })
    } catch (e) {
      console.error('记录播放失败:', e)
    } finally {
      isRecording.value = false
    }
  }

  function setPlaylist(songs, mode = 'list') {
    playlist.value = [...songs]
    playMode.value = mode
    currentIndex.value = -1
    currentSong.value = null
  }

  function playSong(song, index) {
    currentSong.value = song
    currentIndex.value = index
    isPlaying.value = true
    recordPlay(song)
  }

  function togglePlay() {
    isPlaying.value = !isPlaying.value
  }

  function playNext() {
    if (playlist.value.length === 0) return
    
    if (loopMode.value === 'single') {
      isPlaying.value = true
      return
    }

    if (currentIndex.value < playlist.value.length - 1) {
      currentIndex.value++
    } else if (loopMode.value === 'all') {
      currentIndex.value = 0
    } else {
      return
    }

    currentSong.value = playlist.value[currentIndex.value]
    isPlaying.value = true
    recordPlay(currentSong.value)
  }

  function playPrev() {
    if (playlist.value.length === 0) return
    
    if (loopMode.value === 'single') {
      isPlaying.value = true
      return
    }

    if (currentIndex.value > 0) {
      currentIndex.value--
    } else if (loopMode.value === 'all') {
      currentIndex.value = playlist.value.length - 1
    } else {
      return
    }

    currentSong.value = playlist.value[currentIndex.value]
    isPlaying.value = true
    recordPlay(currentSong.value)
  }

  function setLoopMode(mode) {
    loopMode.value = mode
  }

  function toggleLoopMode() {
    if (loopMode.value === 'all') {
      loopMode.value = 'single'
    } else if (loopMode.value === 'single') {
      loopMode.value = 'none'
    } else {
      loopMode.value = 'all'
    }
  }

  function setCurrentTime(time) {
    currentTime.value = time
  }

  function setDuration(time) {
    duration.value = time
  }

  function setVolume(vol) {
    volume.value = vol
  }

  function playFromPlaylist(song) {
    const index = playlist.value.findIndex(s => s.id === song.id)
    if (index !== -1) {
      currentIndex.value = index
      currentSong.value = song
      isPlaying.value = true
      recordPlay(song)
    }
  }

  function removeFromPlaylist(songId) {
    const index = playlist.value.findIndex(s => s.id === songId)
    if (index !== -1) {
      playlist.value.splice(index, 1)
      if (currentIndex.value > index) {
        currentIndex.value--
      } else if (currentIndex.value === index) {
        if (playlist.value.length > 0) {
          if (currentIndex.value >= playlist.value.length) {
            currentIndex.value = playlist.value.length - 1
          }
          currentSong.value = playlist.value[currentIndex.value]
        } else {
          currentIndex.value = -1
          currentSong.value = null
          isPlaying.value = false
        }
      }
    }
  }

  function parseLyrics(rawLyricsText) {
    const lines = rawLyricsText.split(/\r?\n/)
    const parsed = []
    const timeRegex = /\[(\d{2}):(\d{2})\.(\d{2,3})\]/g
    
    for (const line of lines) {
      if (!line.trim()) continue
      
      const times = []
      let match
      let remainingText = line
      
      while ((match = timeRegex.exec(line)) !== null) {
        const minutes = parseInt(match[1])
        const seconds = parseInt(match[2])
        const milliseconds = parseInt(match[3].padEnd(3, '0'))
        const time = minutes * 60 + seconds + milliseconds / 1000
        times.push(time)
      }
      
      remainingText = line.replace(timeRegex, '').trim()
      
      if (remainingText && times.length > 0) {
        for (const time of times) {
          parsed.push({ time, text: remainingText })
        }
      }
    }
    
    return parsed.sort((a, b) => a.time - b.time)
  }

  async function fetchLyrics(song) {
    if (!song) {
      clearLyrics()
      return
    }
    
    if (song.type !== 'kugou' || !song.hash) {
      clearLyrics()
      return
    }
    
    if (lyricsLoading.value) return
    
    lyricsLoading.value = true
    
    try {
      const response = await api.get(`/song/lyrics/${song.hash}`)
      if (response.data.code === 200) {
        rawLyrics.value = response.data.data.lyrics || ''
        lyrics.value = response.data.data.parsed_lyrics || []
        
        if (lyrics.value.length === 0 && rawLyrics.value) {
          lyrics.value = parseLyrics(rawLyrics.value)
        }
      } else {
        clearLyrics()
      }
    } catch (e) {
      console.error('获取歌词失败:', e)
      clearLyrics()
    } finally {
      lyricsLoading.value = false
    }
  }

  function clearLyrics() {
    lyrics.value = []
    rawLyrics.value = ''
    currentLyricIndex.value = -1
  }

  function updateCurrentLyricIndex(time) {
    if (lyrics.value.length === 0) {
      currentLyricIndex.value = -1
      return
    }
    
    let index = -1
    for (let i = 0; i < lyrics.value.length; i++) {
      if (lyrics.value[i].time <= time) {
        index = i
      } else {
        break
      }
    }
    
    currentLyricIndex.value = index
  }

  function toggleLyricsVisible() {
    isLyricsVisible.value = !isLyricsVisible.value
  }

  function setLyricsVisible(visible) {
    isLyricsVisible.value = visible
  }

  const currentLyric = computed(() => {
    if (currentLyricIndex.value >= 0 && currentLyricIndex.value < lyrics.value.length) {
      return lyrics.value[currentLyricIndex.value]
    }
    return null
  })

  const nextLyric = computed(() => {
    if (currentLyricIndex.value >= 0 && currentLyricIndex.value < lyrics.value.length - 1) {
      return lyrics.value[currentLyricIndex.value + 1]
    }
    return null
  })

  watch(currentSong, (newSong) => {
    if (newSong) {
      fetchLyrics(newSong)
    } else {
      clearLyrics()
    }
  })

  watch(currentTime, (newTime) => {
    updateCurrentLyricIndex(newTime)
  })

  return {
    currentSong,
    playlist,
    currentIndex,
    isPlaying,
    playMode,
    loopMode,
    currentTime,
    duration,
    volume,
    hasNext,
    hasPrev,
    lyrics,
    rawLyrics,
    currentLyricIndex,
    isLyricsVisible,
    lyricsLoading,
    currentLyric,
    nextLyric,
    setPlaylist,
    playSong,
    togglePlay,
    playNext,
    playPrev,
    setLoopMode,
    toggleLoopMode,
    setCurrentTime,
    setDuration,
    setVolume,
    playFromPlaylist,
    removeFromPlaylist,
    recordPlay,
    fetchLyrics,
    clearLyrics,
    parseLyrics,
    updateCurrentLyricIndex,
    toggleLyricsVisible,
    setLyricsVisible
  }
})
