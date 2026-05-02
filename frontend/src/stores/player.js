import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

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
    removeFromPlaylist
  }
})
