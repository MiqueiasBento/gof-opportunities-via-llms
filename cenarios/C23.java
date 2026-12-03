import java.util.ArrayList;
import java.util.List;

public class C23 {
    static final class Ponto {
        final int x;
        final int y;
        Ponto(int x, int y) {
            this.x = x;
            this.y = y;
        }
        public String toString() {
            return "(" + x + "," + y + ")";
        }
    }
    static final class Percurso {
        private final List<Ponto> pontos = new ArrayList<>();
        void adicionar(Ponto ponto) {
            pontos.add(ponto);
        }
        double distancia() {
            double total = 0;
            for (int i = 1; i < pontos.size(); i++) {
                Ponto anterior = pontos.get(i - 1);
                Ponto atual = pontos.get(i);
                total += Math.hypot((double) atual.x - anterior.x, (double) atual.y - anterior.y);
            }
            return total;
        }
        List<Ponto> dentro(int limiteX, int limiteY) {
            if (limiteX < 0 || limiteY < 0) throw new IllegalArgumentException();
            List<Ponto> encontrados = new ArrayList<>();
            for (Ponto ponto : pontos) {
                if (ponto.x >= 0 && ponto.y >= 0 && ponto.x <= limiteX && ponto.y <= limiteY)
                    encontrados.add(ponto);
            }
            return List.copyOf(encontrados);
        }
    }
    public static void main(String[] args) {
        Percurso percurso = new Percurso();
        percurso.adicionar(new Ponto(0, 0));
        percurso.adicionar(new Ponto(3, 4));
        percurso.adicionar(new Ponto(6, 4));
        System.out.println(percurso.distancia());
        System.out.println(percurso.dentro(4, 5));
    }
}
