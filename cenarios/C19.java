import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.List;

public class C19 {
    static final class Hospedagem {
        final String hospede;
        final LocalDate entrada;
        final LocalDate saida;
        final int diaria;
        Hospedagem(String hospede, LocalDate entrada, LocalDate saida, int diaria) {
            if (!saida.isAfter(entrada) || diaria <= 0) throw new IllegalArgumentException();
            this.hospede = hospede;
            this.entrada = entrada;
            this.saida = saida;
            this.diaria = diaria;
        }
        long noites() {
            return ChronoUnit.DAYS.between(entrada, saida);
        }
        long valor() {
            return noites() * diaria;
        }
        boolean sobrepoe(Hospedagem outra) {
            return entrada.isBefore(outra.saida) && outra.entrada.isBefore(saida);
        }
    }
    static boolean disponivel(List<Hospedagem> agenda, Hospedagem pedido) {
        for (Hospedagem reserva : agenda) {
            if (reserva.sobrepoe(pedido)) return false;
        }
        return true;
    }
    public static void main(String[] args) {
        LocalDate inicio = LocalDate.of(2026, 6, 1);
        Hospedagem ana = new Hospedagem("Ana", inicio, inicio.plusDays(2), 15000);
        Hospedagem bia = new Hospedagem("Bia", inicio.plusDays(2), inicio.plusDays(4), 15000);
        Hospedagem caio = new Hospedagem("Caio", inicio.plusDays(1), inicio.plusDays(3), 15000);
        List<Hospedagem> agenda = List.of(ana);
        System.out.println("Noites: " + ana.noites());
        System.out.println("Centavos: " + ana.valor());
        System.out.println("Bia: " + disponivel(agenda, bia));
        System.out.println("Caio: " + disponivel(agenda, caio));
    }
}
