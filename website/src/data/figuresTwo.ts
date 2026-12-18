import spec from './figures-2.json';
import { type BookFigure, createFigureBook } from './bookFigures';

export const figuresTwo = createFigureBook(spec.figures as BookFigure[], 'diagrams-2');
