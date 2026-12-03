import java.util.ArrayList;
import java.util.List;

public class C12 {
    static final class Grafico {
        private final List<Double> pontos = new ArrayList<>();
        void incluir(double valor) {
            pontos.add(valor);
        }
        int tamanho() {
            return pontos.size();
        }
    }
    static final class Alarme {
        private final double limite;
        private int disparos;
        Alarme(double limite) {
            this.limite = limite;
        }
        void examinar(double valor) {
            if (valor > limite) disparos++;
        }
        int disparos() {
            return disparos;
        }
    }
    static final class Estacao {
        private double leitura;
        double leitura() {
            return leitura;
        }
        void receber(double valor) {
            if (!Double.isFinite(valor)) throw new IllegalArgumentException();
            leitura = valor;
        }
    }
    static final class Coletor {
        private final Estacao estacao;
        private final Grafico grafico;
        private final Alarme alarme;
        Coletor(Estacao estacao, Grafico grafico, Alarme alarme) {
            this.estacao = estacao;
            this.grafico = grafico;
            this.alarme = alarme;
        }
        void executar(List<Double> lote) {
            for (double valor : lote) {
                estacao.receber(valor);
                grafico.incluir(estacao.leitura());
                alarme.examinar(estacao.leitura());
            }
        }
    }
    public static void main(String[] args) {
        Grafico grafico = new Grafico();
        Alarme alarme = new Alarme(30);
        new Coletor(new Estacao(), grafico, alarme).executar(List.of(25.0, 31.0, 32.0));
        System.out.println("Pontos: " + grafico.tamanho());
        System.out.println("Alarmes: " + alarme.disparos());
    }
}
