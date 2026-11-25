import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;

public class C01 {
    static final class Pedido {
        final BigDecimal subtotal;
        final int quantidade;
        final boolean associado;

        Pedido(String subtotal, int quantidade, boolean associado) {
            this.subtotal = new BigDecimal(subtotal);
            if (this.subtotal.signum() < 0 || quantidade < 1) {
                throw new IllegalArgumentException("Pedido invalido");
            }
            this.quantidade = quantidade;
            this.associado = associado;
        }
    }

    static final class Caixa {
        BigDecimal calcular(Pedido pedido, String campanha) {
            BigDecimal desconto;
            switch (campanha) {
                case "PADRAO":
                    desconto = BigDecimal.ZERO;
                    break;
                case "VOLUME":
                    desconto = pedido.quantidade >= 10
                            ? pedido.subtotal.multiply(new BigDecimal("0.12"))
                            : BigDecimal.ZERO;
                    break;
                case "ASSOCIADOS":
                    desconto = pedido.associado
                            ? pedido.subtotal.multiply(new BigDecimal("0.08"))
                            : BigDecimal.ZERO;
                    break;
                case "FIM_DE_SEMANA":
                    desconto = pedido.subtotal.compareTo(new BigDecimal("200")) >= 0
                            ? new BigDecimal("25") : new BigDecimal("5");
                    break;
                default:
                    throw new IllegalArgumentException("Campanha desconhecida");
            }
            return pedido.subtotal.subtract(desconto).max(BigDecimal.ZERO)
                    .setScale(2, RoundingMode.HALF_UP);
        }

        String emitir(Pedido pedido, String campanha) {
            return "Itens: " + pedido.quantidade + " | Total: " + calcular(pedido, campanha);
        }
    }

    public static void main(String[] args) {
        Caixa caixa = new Caixa();
        List<Pedido> pedidos = List.of(
                new Pedido("240.00", 12, false),
                new Pedido("80.00", 2, true));
        for (Pedido pedido : pedidos) {
            System.out.println(caixa.emitir(pedido, "VOLUME"));
            System.out.println(caixa.emitir(pedido, "ASSOCIADOS"));
            System.out.println(caixa.emitir(pedido, "FIM_DE_SEMANA"));
        }
    }
}
