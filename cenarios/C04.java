import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.List;

public class C04 {
    static final class Emprestimo {
        final String titulo;
        final LocalDate retirada;
        final LocalDate devolucaoPrevista;
        final LocalDate devolucaoReal;

        Emprestimo(String titulo, LocalDate retirada,
                   LocalDate devolucaoPrevista, LocalDate devolucaoReal) {
            if (titulo == null || titulo.isBlank() || retirada == null
                    || devolucaoPrevista == null || devolucaoReal == null) {
                throw new IllegalArgumentException("Dados ausentes");
            }
            if (devolucaoPrevista.isBefore(retirada) || devolucaoReal.isBefore(retirada)) {
                throw new IllegalArgumentException("Datas invalidas");
            }
            this.titulo = titulo;
            this.retirada = retirada;
            this.devolucaoPrevista = devolucaoPrevista;
            this.devolucaoReal = devolucaoReal;
        }

        long diasDeAtraso() {
            return Math.max(0, ChronoUnit.DAYS.between(devolucaoPrevista, devolucaoReal));
        }

        String situacao() {
            if (devolucaoReal.isBefore(devolucaoPrevista)) {
                return "Antecipada";
            }
            if (devolucaoReal.equals(devolucaoPrevista)) {
                return "No prazo";
            }
            return "Atrasada";
        }
    }

    static String resumir(List<Emprestimo> emprestimos) {
        StringBuilder texto = new StringBuilder();
        long totalDias = 0;
        for (Emprestimo emprestimo : emprestimos) {
            totalDias += emprestimo.diasDeAtraso();
            texto.append(emprestimo.titulo).append(": ")
                    .append(emprestimo.situacao()).append('\n');
        }
        return texto.append("Dias de atraso: ").append(totalDias).toString();
    }

    public static void main(String[] args) {
        LocalDate inicio = LocalDate.of(2026, 3, 1);
        LocalDate limite = inicio.plusDays(7);
        List<Emprestimo> emprestimos = List.of(
                new Emprestimo("Livro A", inicio, limite, inicio.plusDays(5)),
                new Emprestimo("Livro B", inicio, limite, limite),
                new Emprestimo("Livro C", inicio, limite, inicio.plusDays(10)));
        System.out.println(resumir(emprestimos));
    }
}
