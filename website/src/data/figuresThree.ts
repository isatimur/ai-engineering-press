import spec from './figures-3.json';
import { type BookFigure, createFigureBook } from './bookFigures';

export const figuresThree = createFigureBook(spec.figures as BookFigure[], 'diagrams-3');
