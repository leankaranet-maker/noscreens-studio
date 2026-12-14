// Heavy rounded display face for titles and 3D words, plus a sans for small labels. Greek included.
import {loadFont as loadSans} from '@remotion/google-fonts/FiraSans';
import {loadFont as loadMono} from '@remotion/google-fonts/FiraMono';
import {loadFont as loadDisplay} from '@remotion/google-fonts/Manrope';

const subsets: ('greek' | 'latin')[] = ['greek', 'latin'];

export const sans = loadSans('normal', {weights: ['500', '600', '700', '800'], subsets}).fontFamily;
export const mono = loadMono('normal', {weights: ['400', '500'], subsets}).fontFamily;
export const display = loadDisplay('normal', {weights: ['600', '700', '800'], subsets}).fontFamily;
