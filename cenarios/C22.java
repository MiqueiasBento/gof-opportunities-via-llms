import java.util.ArrayList;
import java.util.List;

public class C22 {
    static final class Amostra {
        final double valor;
        final String unidade;
        Amostra(double valor, String unidade) {
            if (!Double.isFinite(valor)) throw new IllegalArgumentException();
            this.valor = valor;
            this.unidade = unidade;
        }
        double celsius() {
            switch (unidade) {
                case "C": return valor;
                case "F": return (valor - 32) * 5 / 9;
                case "K": return valor - 273.15;
                default: throw new IllegalArgumentException("Unidade inválida");
            }
        }
    }
    static List<Double> converter(List<Amostra> amostras) {
        List<Double> resultado = new ArrayList<>();
        for (Amostra amostra : amostras) {
            double valor = amostra.celsius();
            if (valor < -273.15) throw new IllegalArgumentException("Temperatura impossível");
            resultado.add(valor);
        }
        return List.copyOf(resultado);
    }
    public static void main(String[] args) {
        List<Amostra> amostras = List.of(new Amostra(0, "C"),
                new Amostra(32, "F"), new Amostra(273.15, "K"));
        List<Double> valores = converter(amostras);
        System.out.println(valores);
        double soma = 0;
        for (double valor : valores) soma += valor;
        System.out.println("Média: " + soma / valores.size());
    }
}
