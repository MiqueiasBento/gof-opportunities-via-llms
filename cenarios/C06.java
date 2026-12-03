import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;

public class C06 {
    static final class Medicao {
        final LocalTime hora;
        final double valor;
        Medicao(String hora, double valor) {
            if (!Double.isFinite(valor)) throw new IllegalArgumentException();
            this.hora = LocalTime.parse(hora);
            this.valor = valor;
        }
    }

    static final class Consulta {
        double resumir(List<Medicao> serie, LocalTime inicio, String criterio) {
            List<Double> valores = new ArrayList<>();
            for (Medicao medicao : serie) {
                if (!medicao.hora.isBefore(inicio)) valores.add(medicao.valor);
            }
            if (valores.isEmpty()) throw new IllegalArgumentException("Janela vazia");
            if (criterio.equals("MEDIA")) {
                double soma = 0;
                for (double valor : valores) soma += valor;
                return soma / valores.size();
            }
            if (criterio.equals("MEDIANA")) {
                valores.sort(Double::compare);
                int meio = valores.size() / 2;
                return valores.size() % 2 == 0
                        ? (valores.get(meio - 1) + valores.get(meio)) / 2 : valores.get(meio);
            }
            if (criterio.equals("PICO")) {
                double maior = valores.get(0);
                for (double valor : valores) maior = Math.max(maior, valor);
                return maior;
            }
            throw new IllegalArgumentException("Critério desconhecido");
        }
    }

    public static void main(String[] args) {
        List<Medicao> serie = List.of(new Medicao("08:00", 18),
                new Medicao("09:00", 20), new Medicao("10:00", 40));
        Consulta consulta = new Consulta();
        for (String criterio : List.of("MEDIA", "MEDIANA", "PICO")) {
            System.out.println(criterio + ": " + consulta.resumir(serie,
                    LocalTime.of(8, 0), criterio));
        }
    }
}
