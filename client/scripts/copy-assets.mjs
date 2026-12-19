import fs from 'node:fs'
import path from 'node:path'

// Copy Cesium

const cesium_src = path.resolve('node_modules/cesium/Build/Cesium')
const cesium_dest = path.resolve('out/renderer/cesium')

fs.rmSync(cesium_dest, { recursive: true, force: true })
fs.mkdirSync(cesium_dest, { recursive: true })
fs.cpSync(cesium_src, cesium_dest, { recursive: true })

console.log('✔ Cesium assets copied to out/renderer/cesium')

// Copy assets

const assets_src = path.resolve('src/renderer')
const assets_dest = path.resolve('out/renderer')

fs.copyFileSync(
    path.join(assets_src, "SpacecraftDynamicsLab.png"),
    path.join(assets_dest, 'SpacecraftDynamicsLab.png'))

fs.copyFileSync(
    path.join(assets_src, "splash.html"),
    path.join(assets_dest, 'splash.html'))

console.log('✔ Assets copied to out/renderer/')
