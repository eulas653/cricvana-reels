import {loadFont as loadTeko} from '@remotion/google-fonts/Teko';
import {loadFont as loadNoto} from '@remotion/google-fonts/NotoSansDevanagari';
import {loadFont as loadOrbitron} from '@remotion/google-fonts/Orbitron';
import {loadFont as loadBaloo} from '@remotion/google-fonts/Baloo2';
import {loadFont as loadHind} from '@remotion/google-fonts/Hind';

export const TEKO = loadTeko('normal', {weights: ['500', '600', '700'], subsets: ['devanagari', 'latin']}).fontFamily;
export const NOTO = loadNoto('normal', {weights: ['700', '800', '900'], subsets: ['devanagari', 'latin']}).fontFamily;
export const BALOO = loadBaloo('normal', {weights: ['800'], subsets: ['devanagari', 'latin']}).fontFamily;
export const HIND = loadHind('normal', {weights: ['700'], subsets: ['devanagari', 'latin']}).fontFamily;
export const ORB = loadOrbitron('normal', {weights: ['700', '900'], subsets: ['latin']}).fontFamily;

export const C = {
  bg: '#05060f',
  navy: '#0a1030',
  cyan: '#00f0ff',
  pink: '#ff2bd6',
  lime: '#b6ff00',
  red: '#ff2d55',
  gold: '#ffc83d',
  white: '#ffffff',
};

export const glow = (color: string, s = 1) =>
  `0 0 ${6 * s}px ${color}, 0 0 ${16 * s}px ${color}, 0 0 ${36 * s}px ${color}, 0 0 ${70 * s}px ${color}`;

export const FPS = 30;
